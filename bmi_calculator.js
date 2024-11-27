// Boy ve kilo kontrolü yaparak doğru değerlerin girilmesini sağlıyoruz
let weight;
while (true) {
    weight = parseFloat(prompt("Enter your weight in kg example 86: "));
    if (weight < 10 || weight > 300) {
        alert("Invalid weight! Please enter a weight between 10 kg and 300 kg.");
        continue;  // Kilo hatalıysa yeniden girmesini sağla
    } else {
        break;  // Kilo doğruysa döngüden çık
    }
}

let height;
while (true) {
    height = parseFloat(prompt("Enter your height in meters example 1.74: "));
    if (height < 0.65 || height > 3) {
        alert("Invalid height! Please enter a height between 0.65 meters and 3 meters.");
        continue;  // Boy hatalıysa yeniden girmesini sağla
    } else {
        break;  // Boy doğruysa döngüden çık
    }
}

// BMI hesaplama
let BMI_calculation = weight / (height ** 2);
alert(`Your BMI is: ${BMI_calculation.toFixed(2)}`);

// BMI'ye göre açıklamalar
let category;
if (BMI_calculation < 18.5) {
    alert("Your BMI indicates that you are underweight. This can be a sign of malnutrition or other health concerns. Being underweight may weaken your immune system, decrease muscle strength, and increase the risk of certain illnesses. It's important to consult a healthcare professional to ensure you're maintaining a healthy weight.");
    category = "underweight";
} else if (18.5 <= BMI_calculation && BMI_calculation <= 24.9) {
    alert("Your BMI is within the normal range. This indicates a healthy weight. Keep maintaining a balanced diet and regular exercise to stay healthy!");
    category = "normal";
} else if (25.0 <= BMI_calculation && BMI_calculation <= 29.9) {
    alert("Your BMI indicates that you are overweight. While this may not always mean poor health, being overweight can increase the risk of health problems. Consider adopting a healthier diet and increasing physical activity.");
    category = "overweight";
} else if (30.0 <= BMI_calculation && BMI_calculation <= 39.9) {
    alert("Your BMI indicates that you are obese. Obesity is linked to a higher risk of serious health issues such as diabetes, heart disease, and joint problems. It's recommended to seek guidance from a healthcare provider for weight management.");
    category = "obese";
} else {
    alert("Your BMI indicates that you are morbidly obese. This is a serious condition that can significantly impact your health. It's crucial to consult a healthcare professional to explore options for achieving a healthier weight.");
    category = "morbidly obese";
}

// Kullanıcıya beslenme desteği sorusu
let support = prompt("Would you like to receive dietary advice? (yes/no): ").toLowerCase().trim();

if (support === "yes") {
    if (category === "underweight") {
        alert("\nDietary Advice for Underweight:\nFor example: Include more calorie-dense foods like nuts, seeds, and whole grains. Consider healthy fats and proteins in your diet to gain weight healthily.");
    } else if (category === "normal") {
        alert("\nDietary Advice for Normal BMI:\nFor example: Continue with a balanced diet rich in vegetables, fruits, lean proteins, and whole grains. Stay active and hydrated.");
    } else if (category === "overweight") {
        alert("\nDietary Advice for Overweight:\nFor example: Reduce processed foods, sugar, and unhealthy fats. Incorporate more vegetables, lean proteins, and fiber-rich foods into your meals.");
    } else if (category === "obese") {
        alert("\nDietary Advice for Obese:\nFor example: Focus on portion control and opt for nutrient-dense, low-calorie foods. Regular physical activity is essential for weight management.");
    } else if (category === "morbidly obese") {
        alert("\nDietary Advice for Morbidly Obese:\nFor example: Work closely with a healthcare provider to design a sustainable dietary and exercise plan. Avoid crash diets and focus on long-term lifestyle changes.");
    }
} else {
    alert("\nThank you! Stay healthy!");
}

