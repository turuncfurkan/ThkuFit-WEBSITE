(function ($) {
	
	"use strict";

	// Safe jQuery UI initialization
	function safeInitTabs() {
		// Only proceed if jQuery is actually loaded
		if (typeof $ === 'undefined') return;
		
		// Create a safe reference to jQuery UI tabs
		var jQueryUITabs = $.fn.tabs;
		
		if ($("#tabs").length && typeof jQueryUITabs === 'function') {
			try {
				$("#tabs").tabs();
			} catch (err) {
				console.warn('Tabs initialization failed:', err);
			}
		}
	}

	// Safe document ready handler
	function init() {
		try {
			// Initialize tabs
			safeInitTabs();
			
			// Initialize scroll handlers
			$(window).scroll(function() {
				if ($('.header-text').length) {
					var scroll = $(window).scrollTop();
					var box = $('.header-text').height();
					var header = $('header').height();

					if (scroll >= box - header) {
						$("header").addClass("background-header");
					} else {
						$("header").removeClass("background-header");
					}
				}
			});

			// Menu trigger
			if($('.menu-trigger').length){
				$(".menu-trigger").on('click', function() {    
					$(this).toggleClass('active');
					$('.header-area .nav').slideToggle(200);
				});
			}

			// Schedule filter
			$('.schedule-filter li').on('click', function() {
				var tsfilter = $(this).data('tsfilter');
				$('.schedule-filter li').removeClass('active');
				$(this).addClass('active');
				if (tsfilter == 'all') {
					$('.schedule-table').removeClass('filtering');
					$('.ts-item').removeClass('show');
				} else {
					$('.schedule-table').addClass('filtering');
				}
				$('.ts-item').each(function() {
					$(this).removeClass('show');
					if ($(this).data('tsmeta') == tsfilter) {
						$(this).addClass('show');
					}
				});
			});

		} catch (err) {
			console.warn('Initialization error:', err);
		}
	}

	// Try to initialize when DOM is ready
	if (document.readyState === 'complete' || document.readyState === 'interactive') {
		setTimeout(init, 1);
	} else {
		document.addEventListener('DOMContentLoaded', init);
	}

})(window.jQuery || jQuery);