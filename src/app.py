from sanic import Sanic, response
from pathlib import Path
from motor.motor_asyncio import AsyncIOMotorClient
from jose import jwt
import bcrypt
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta
from bson import json_util
import json
from bson import ObjectId
import requests

# Load environment variables
load_dotenv()

app = Sanic(__name__)

# Configure MongoDB
app.ctx.mongo = AsyncIOMotorClient(os.getenv('MONGO_URI'))
app.ctx.db = app.ctx.mongo.fitness_app

# Serve static files
app.static("/static", "./static")

CACHE_EXPIRATION_SECONDS = int(os.getenv('CACHE_EXPIRATION_SECONDS', '300'))  # Default 5 minutes
OLLAMA_ENDPOINT = os.getenv('OLLAMA_ENDPOINT', 'http://ollama:11434/api/generate')

# Add timeout constant
OLLAMA_TIMEOUT_SECONDS = 60

def ask_ollama(prompt):
    try:
        response = requests.post(
            OLLAMA_ENDPOINT, 
            json={
                'model': 'tinyllama', 
                'prompt': prompt,
                'stream': False,
                'options': {
                    'temperature': 0.3,  # Lower temperature for more consistent output
                    'top_k': 10,        # Reduced from 40 to speed up response
                    'top_p': 0.9,
                }
            },
            timeout=OLLAMA_TIMEOUT_SECONDS  # Add timeout
        )
        return response.json()['response']
    except requests.Timeout:
        raise TimeoutError("Ollama request timed out")
    except Exception as e:
        raise Exception(f"Ollama request failed: {str(e)}")

async def get_cached_response(prompt, db):
    """Get cached response from MongoDB if it exists and is fresh"""
    cache = await db.ollama_cache.find_one({"prompt": prompt})
    if cache:
        # Check if cache is within expiration time
        cache_age = datetime.utcnow() - cache["created_at"]
        if cache_age.total_seconds() < CACHE_EXPIRATION_SECONDS:
            return cache["response"]
        else:
            # Delete old cache entry
            await db.ollama_cache.delete_one({"_id": cache["_id"]})
    return None

async def cache_response(prompt, response, db):
    """Cache the response in MongoDB"""
    # Remove any existing cache for this prompt first
    await db.ollama_cache.delete_many({"prompt": prompt})
    
    # Insert new cache entry
    await db.ollama_cache.insert_one({
        "prompt": prompt,
        "response": response,
        "created_at": datetime.utcnow()
    })

async def ask_ollama_with_cache(prompt, db):
    """Get response from cache if fresh, otherwise call Ollama and cache the result"""
    # Check cache first
    cached_response = await get_cached_response(prompt, db)
    if cached_response:
        return cached_response

    # If not in cache or cache is stale, call Ollama
    response = ask_ollama(prompt)
    

    print(response)
    
    # Cache the new response
    await cache_response(prompt, response, db)
    
    return response

# Route handlers for HTML pages
@app.route("/")
async def index(request):
    return await response.file("./static/index.html")

@app.route("/login")
async def login(request):
    return await response.file("./static/login.html")

@app.route("/sign-up")
async def signup(request):
    return await response.file("./static/sign-up.html")

@app.route("/exercise-plan")
async def exercise_plan(request):
    return await response.file("./static/exercise-plan.html")

@app.route("/user")
async def user(request):
    return await response.file("./static/user.html")

@app.route("/profile-update")
async def profile_update(request):
    return await response.file("./static/profile-update.html")

@app.route("/goals")
async def goals(request):
    return await response.file("./static/goals.html")

# Catch-all route for other static files
@app.route("/<path:path>")
async def catch_all(request, path):
    file_path = Path(f"./static/{path}")
    if file_path.suffix == "":
        html_path = file_path.with_suffix(".html")
        if html_path.exists():
            return await response.file(str(html_path))
    return await response.file(f"./static/{path}")

# Auth API endpoints
@app.route("/api/register", methods=["POST"])
async def api_register(request):
    try:
        data = request.json
        # Check if user already exists
        existing_user = await app.ctx.db.users.find_one({"email": data["email"]})
        if existing_user:
            return response.json({"message": "Email already registered"}, status=400)

        # Hash password
        hashed = bcrypt.hashpw(data["password"].encode('utf-8'), bcrypt.gensalt())
        
        # Create user document
        user = {
            "email": data["email"],
            "password": hashed.decode('utf-8'),
            "name": data.get("name", ""),
            "gender": data.get("gender", ""),
            "created_at": datetime.utcnow()
        }
        
        result = await app.ctx.db.users.insert_one(user)
        
        # Create a response without the password
        user_response = {
            "_id": str(result.inserted_id),
            "email": user["email"],
            "name": user["name"],
            "gender": user["gender"],
            "created_at": json.loads(json_util.dumps(user["created_at"]))
        }
        
        return response.json({"message": "Registration successful", "user": user_response})
    except Exception as e:
        return response.json({"message": str(e)}, status=500)

@app.route("/api/login", methods=["POST"])
async def api_login(request):
    try:
        data = request.json
        user = await app.ctx.db.users.find_one({"email": data["email"]})
        
        if not user or not bcrypt.checkpw(data["password"].encode('utf-8'), 
                                        user["password"].encode('utf-8')):
            return response.json({"message": "Invalid credentials"}, status=401)

        # Create JWT token
        token = jwt.encode(
            {
                "user_id": str(user["_id"]),
                "email": user["email"],
                "exp": datetime.utcnow() + timedelta(days=1)
            },
            os.getenv('JWT_SECRET_KEY'),
            algorithm="HS256"
        )

        # Create a response without the password
        user_response = {
            "_id": str(user["_id"]),
            "email": user["email"],
            "name": user.get("name", ""),
            "gender": user.get("gender", ""),
            "created_at": json.loads(json_util.dumps(user["created_at"]))
        }

        return response.json({
            "token": token,
            "user": user_response
        })
    except Exception as e:
        return response.json({"message": str(e)}, status=500)

@app.route("/api/profile/update", methods=["PUT"])
async def update_profile(request):
    try:
        # Get the token from the Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return response.json({"message": "No authorization token provided"}, status=401)
        
        token = auth_header.split(' ')[1]
        
        # Verify token and get user info
        try:
            payload = jwt.decode(token, os.getenv('JWT_SECRET_KEY'), algorithms=["HS256"])
            user_id = payload['user_id']
        except:
            return response.json({"message": "Invalid token"}, status=401)

        data = request.json
        update_data = {}

        # Add fields to update if they exist in request
        if "name" in data:
            update_data["name"] = data["name"]
        if "email" in data:
            # Check if email is already taken by another user
            existing_user = await app.ctx.db.users.find_one({
                "email": data["email"],
                "_id": {"$ne": ObjectId(user_id)}
            })
            if existing_user:
                return response.json({"message": "Email already in use"}, status=400)
            update_data["email"] = data["email"]
        if "password" in data and data["password"]:
            hashed = bcrypt.hashpw(data["password"].encode('utf-8'), bcrypt.gensalt())
            update_data["password"] = hashed.decode('utf-8')

        # Update user in database
        if update_data:
            result = await app.ctx.db.users.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": update_data}
            )
            
            if result.modified_count == 0:
                return response.json({"message": "No changes made"}, status=400)

            # Get updated user data
            updated_user = await app.ctx.db.users.find_one({"_id": ObjectId(user_id)})
            
            # Create response without sensitive data
            user_response = {
                "_id": str(updated_user["_id"]),
                "email": updated_user["email"],
                "name": updated_user.get("name", ""),
                "created_at": json.loads(json_util.dumps(updated_user["created_at"]))
            }

            return response.json({
                "message": "Profile updated successfully",
                "user": user_response
            })
        else:
            return response.json({"message": "No data to update"}, status=400)

    except Exception as e:
        return response.json({"message": str(e)}, status=500)

@app.route("/api/goals", methods=["GET", "POST"])
async def handle_goals(request):
    try:
        # Get the token from the Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return response.json({"message": "No authorization token provided"}, status=401)
        
        token = auth_header.split(' ')[1]
        
        # Verify token and get user info
        try:
            payload = jwt.decode(token, os.getenv('JWT_SECRET_KEY'), algorithms=["HS256"])
            user_id = payload['user_id']
        except:
            return response.json({"message": "Invalid token"}, status=401)

        if request.method == "GET":
            goals = await app.ctx.db.goals.find_one({"user_id": user_id})
            if goals:
                # Convert ObjectId and datetime to string format
                goals['_id'] = str(goals['_id'])
                goals['updated_at'] = goals['updated_at'].isoformat()
                if isinstance(goals['user_id'], ObjectId):
                    goals['user_id'] = str(goals['user_id'])
            return response.json({"goals": goals if goals else {}})

        elif request.method == "POST":
            data = request.json
            current_time = datetime.utcnow()
            goals_data = {
                "user_id": user_id,
                "workout_time": data["workout_time"],
                "calories_burned": data["calories_burned"],
                "water_intake": data["water_intake"],
                "updated_at": current_time
            }
            
            # Update or insert goals
            result = await app.ctx.db.goals.update_one(
                {"user_id": user_id},
                {"$set": goals_data},
                upsert=True
            )
            
            # Convert datetime to string format for JSON response
            goals_data['updated_at'] = goals_data['updated_at'].isoformat()
            if isinstance(goals_data['user_id'], ObjectId):
                goals_data['user_id'] = str(goals_data['user_id'])
                
            return response.json({"message": "Goals updated successfully", "goals": goals_data})

    except Exception as e:
        return response.json({"message": str(e)}, status=500)

@app.route("/api/chat", methods=["POST"])
async def chat(request):
    try:
        # Ensure the request has valid JSON content type
        if not request.content_type == "application/json":
            return response.json(
                {"error": "Content-Type must be application/json"}, 
                status=400
            )

        # Parse JSON body
        data = request.json
        
        # Validate message field
        if not isinstance(data, dict) or "message" not in data:
            return response.json(
                {"error": "Request body must contain a 'message' field"}, 
                status=400
            )

        message = data["message"]
        if not isinstance(message, str):
            return response.json(
                {"error": "Message must be a string"}, 
                status=400
            )

        # Call Ollama with the user's message
        ai_response = await ask_ollama_with_cache(message, app.ctx.db)
        
        return response.json({
            "response": ai_response
        })
    except Exception as e:
        return response.json(
            {"error": f"Server error: {str(e)}"}, 
            status=500
        )

def clean_and_validate_json_response(ai_response):
    """Clean and validate AI response to ensure valid JSON"""
    try:
        # Remove any markdown code blocks and extra text
        cleaned = ai_response.replace('```json', '').replace('```', '').strip()
        
        # Find the first '{' and last '}'
        start_idx = cleaned.find('{')
        end_idx = cleaned.rfind('}')
        
        if start_idx == -1 or end_idx == -1:
            raise ValueError("No JSON object found in response")
            
        json_str = cleaned[start_idx:end_idx + 1]
        
        # Parse JSON to validate structure
        exercise_plan = json.loads(json_str)
        
        # Fix the main_exercise key if needed
        if "main_exercise" in exercise_plan and "main_exercises" not in exercise_plan:
            exercise_plan["main_exercises"] = exercise_plan.pop("main_exercise")

        # Convert rep_counts to reps if needed
        if "main_exercises" in exercise_plan:
            for exercise in exercise_plan["main_exercises"]:
                if "rep_counts" in exercise:
                    exercise["reps"] = exercise["rep_counts"][0]  # Take the first value
                    del exercise["rep_counts"]
        
        # Validate required structure
        required_keys = ["warmup", "main_exercises", "cardio", "cooldown"]
        if not all(key in exercise_plan for key in required_keys):
            raise ValueError("Missing required keys in exercise plan")
            
        # Validate main_exercises structure
        if not isinstance(exercise_plan["main_exercises"], list):
            raise ValueError("main_exercises must be an array")
            
        for exercise in exercise_plan["main_exercises"]:
            required_exercise_keys = ["name", "sets", "reps", "description", "type"]
            if not all(key in exercise for key in required_exercise_keys):
                raise ValueError("Invalid exercise structure")
            if exercise["type"] not in ["upper", "lower"]:
                raise ValueError("Exercise type must be 'upper' or 'lower'")
            
        return exercise_plan
        
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON format: {str(e)}")
    except Exception as e:
        raise ValueError(f"Error processing response: {str(e)}")

@app.route("/api/exercise-plan", methods=["GET"])
async def get_exercise_plan(request):
    try:
        # Verify authentication
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return response.json({"message": "No authorization token provided"}, status=401)
        
        token = auth_header.split(' ')[1]
        
        try:
            payload = jwt.decode(token, os.getenv('JWT_SECRET_KEY'), algorithms=["HS256"])
            user_id = payload['user_id']
        except:
            return response.json({"message": "Invalid token"}, status=401)

        # Check if this is a refresh request
        is_refresh = 'refresh' in request.args
        
        try:
            # More specific prompt to ensure correct format
            prompt = """Generate a workout plan in exactly this JSON format (no additional text or explanation):
            {
                "warmup": {
                    "description": "5 minute jog",
                    "duration": "5 minutes"
                },
                "main_exercises": [
                    {
                        "name": "Push-ups",
                        "sets": 3,
                        "reps": 10,
                        "description": "Chest exercise",
                        "type": "upper"
                    },
                    {
                        "name": "Squats",
                        "sets": 3,
                        "reps": 15,
                        "description": "Leg exercise",
                        "type": "lower"
                    }
                ],
                "cardio": {
                    "description": "Steady-state running",
                    "duration": "15 minutes"
                },
                "cooldown": {
                    "description": "Stretching",
                    "duration": "5 minutes"
                }
            }"""

            # Default plan to use if AI fails
            default_plan = {
                "warmup": {"description": "5 minute jog", "duration": "5 minutes"},
                "main_exercises": [
                    {"name": "Push-ups", "sets": 3, "reps": 10, "description": "Chest exercise", "type": "upper"},
                    {"name": "Squats", "sets": 3, "reps": 15, "description": "Leg exercise", "type": "lower"}
                ],
                "cardio": {"description": "Steady-state running", "duration": "15 minutes"},
                "cooldown": {"description": "Stretching", "duration": "5 minutes"}
            }

            try:
                if is_refresh:
                    # Bypass cache and get fresh response from Ollama
                    ai_response = ask_ollama(prompt)
                    # Cache the new response
                    await cache_response(prompt, ai_response, app.ctx.db)
                else:
                    # Use cached response if available
                    ai_response = await ask_ollama_with_cache(prompt, app.ctx.db)

                exercise_plan = clean_and_validate_json_response(ai_response)
                return response.json({"exercise_plan": exercise_plan})
            except (TimeoutError, ValueError) as e:
                print(f"Error with AI response, using default plan: {str(e)}")
                return response.json({"exercise_plan": default_plan})
                
        except Exception as e:
            print(f"Unexpected error: {str(e)}")
            return response.json({"exercise_plan": default_plan})
            
    except Exception as e:
        return response.json({
            "message": "Failed to generate exercise plan",
            "error": str(e)
        }, status=500)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8008, debug=True)
