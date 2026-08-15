from django.core.management.base import BaseCommand
from recommendations.models import Restaurant, Review
from recommendations.recommender import ContentBasedRecommender

RESTAURANTS = [
    {
        "name": "Bella Napoli", "cuisine": "italian", "price_range": 3,
        "location": "Indiranagar, Bangalore", "address": "100 Feet Road, HAL 2nd Stage, Indiranagar, Bangalore 560038",
        "description": "Authentic Neapolitan pizza and pasta crafted with imported Italian ingredients. Wood-fired oven, romantic ambiance.",
        "tags": "romantic, wood-fired, pasta, pizza, wine, date-night",
        "phone": "+91-80-4112-3456", "opening_hours": "Mon–Sun 12:00 PM – 11:00 PM",
        "swiggy_url": "https://www.swiggy.com/restaurants/bella-napoli-bangalore",
        "zomato_url": "https://www.zomato.com/bangalore/bella-napoli-indiranagar",
        "uber_eats_url": "", "google_maps_url": "https://maps.google.com/?q=Bella+Napoli+Indiranagar+Bangalore",
        "status": "featured",
        "reviews": [
            ("Alice M.", 5, "Absolutely incredible pizza! The crust was perfectly charred and the sauce was divine. Best Italian in the city by far!"),
            ("Bob K.", 4, "Lovely atmosphere and great pasta. The carbonara was creamy and authentic. Service was friendly and attentive."),
            ("Carol T.", 5, "Outstanding experience! The wine selection paired beautifully with the food. Romantic and cozy setting."),
            ("David L.", 3, "Good food but a bit overpriced. The wait was long even with a reservation."),
            ("Emma S.", 5, "The best tiramisu I've ever had! Every dish was a masterpiece. Will definitely return."),
        ]
    },
    {
        "name": "Dragon Palace", "cuisine": "chinese", "price_range": 2,
        "location": "Koramangala, Bangalore", "address": "80 Feet Road, 5th Block, Koramangala, Bangalore 560034",
        "description": "Traditional Cantonese and Szechuan dishes. Famous for dim sum brunch and Peking duck.",
        "tags": "dim-sum, family-friendly, takeout, spicy, authentic, chinese",
        "phone": "+91-80-4567-8901", "opening_hours": "Mon–Sun 10:00 AM – 10:00 PM",
        "swiggy_url": "https://www.swiggy.com/restaurants/dragon-palace-koramangala",
        "zomato_url": "https://www.zomato.com/bangalore/dragon-palace-koramangala",
        "uber_eats_url": "https://www.ubereats.com/store/dragon-palace-bangalore",
        "google_maps_url": "https://maps.google.com/?q=Dragon+Palace+Koramangala+Bangalore",
        "status": "active",
        "reviews": [
            ("Frank Z.", 5, "The dim sum here is absolutely amazing! Fresh dumplings, perfectly steamed bao. Incredible value."),
            ("Grace W.", 4, "Great Peking duck, crispy skin and tender meat. The service was fast and friendly."),
            ("Henry P.", 2, "Disappointed with the spice level, wasn't what I expected. Food was bland and cold."),
            ("Isabel R.", 5, "Best Chinese restaurant in the area! Authentic flavors that remind me of home. Highly recommend!"),
            ("Jack N.", 4, "Solid dim sum brunch. The har gow and siu mai were fresh and delicious."),
        ]
    },
    {
        "name": "Spice Garden", "cuisine": "indian", "price_range": 2,
        "location": "MG Road, Bangalore", "address": "Brigade Road, Near MG Road Metro, Bangalore 560001",
        "description": "Vibrant North and South Indian cuisine with a stunning spice-forward menu. Famous for butter chicken and biryani.",
        "tags": "vegetarian-friendly, spicy, curry, buffet, family, thali",
        "phone": "+91-80-2212-9900", "opening_hours": "Mon–Sun 11:30 AM – 10:30 PM",
        "swiggy_url": "https://www.swiggy.com/restaurants/spice-garden-mg-road",
        "zomato_url": "https://www.zomato.com/bangalore/spice-garden-mg-road",
        "uber_eats_url": "", "google_maps_url": "https://maps.google.com/?q=Spice+Garden+MG+Road+Bangalore",
        "status": "featured",
        "reviews": [
            ("Karen O.", 5, "The butter chicken is absolutely heavenly! Rich, creamy, and perfectly spiced. Amazing naan bread too."),
            ("Liam S.", 5, "Best biryani in town! The spices were balanced perfectly. Great vegetarian options."),
            ("Mia T.", 4, "Wonderful lunch buffet with great variety. The dal makhani was outstanding."),
            ("Noah V.", 3, "Decent food but service was slow. The samosas were a bit oily."),
            ("Olivia B.", 5, "Incredible flavors! The mango lassi was refreshing and the paneer dishes were superb."),
        ]
    },
    {
        "name": "El Rancho", "cuisine": "mexican", "price_range": 2,
        "location": "HSR Layout, Bangalore", "address": "27th Main, Sector 2, HSR Layout, Bangalore 560102",
        "description": "Authentic Mexican street food and traditional recipes from Oaxaca. Famous for tacos al pastor and fresh guacamole.",
        "tags": "tacos, margaritas, happy-hour, outdoor-seating, casual, nachos",
        "phone": "+91-80-3345-6789", "opening_hours": "Tue–Sun 11:00 AM – 11:00 PM",
        "swiggy_url": "https://www.swiggy.com/restaurants/el-rancho-hsr-layout",
        "zomato_url": "https://www.zomato.com/bangalore/el-rancho-hsr-layout",
        "uber_eats_url": "https://www.ubereats.com/store/el-rancho-bangalore",
        "google_maps_url": "https://maps.google.com/?q=El+Rancho+HSR+Layout+Bangalore",
        "status": "active",
        "reviews": [
            ("Peter C.", 5, "The tacos al pastor are out of this world! Perfectly marinated pork with fresh pineapple. Outstanding!"),
            ("Quinn D.", 4, "Great margaritas and guacamole made fresh tableside. Fun atmosphere."),
            ("Rachel E.", 5, "Authentic Mexican flavors that transport you to Mexico City. The mole sauce was incredible."),
            ("Sam F.", 2, "Service was terrible and the food took forever. The tacos were cold when they arrived."),
            ("Tina G.", 4, "Delicious enchiladas and the salsa verde is addictive. Good portion sizes."),
        ]
    },
    {
        "name": "Sakura Sushi", "cuisine": "japanese", "price_range": 3,
        "location": "UB City, Bangalore", "address": "UB City Mall, Vittal Mallya Road, Bangalore 560001",
        "description": "Premium omakase and traditional sushi crafted by master chef Tanaka. Fresh fish flown in daily from Japan.",
        "tags": "sushi, omakase, premium, sake, romantic, fine-dining",
        "phone": "+91-80-4488-0011", "opening_hours": "Tue–Sun 5:00 PM – 11:00 PM",
        "swiggy_url": "", "zomato_url": "https://www.zomato.com/bangalore/sakura-sushi-ub-city",
        "uber_eats_url": "", "google_maps_url": "https://maps.google.com/?q=Sakura+Sushi+UB+City+Bangalore",
        "status": "featured",
        "reviews": [
            ("Uma H.", 5, "The omakase experience was transcendent! Chef Tanaka's skills are extraordinary. Every piece was perfection."),
            ("Victor I.", 5, "Freshest sushi I've ever had. The toro melted in my mouth. Worth every penny!"),
            ("Wendy J.", 4, "Amazing quality fish and beautiful presentation. The sake pairing was excellent."),
            ("Xander K.", 3, "Good sushi but very expensive. Great for special occasions only."),
            ("Yara L.", 5, "Absolutely stunning experience. The attention to detail is remarkable. Best restaurant in the city!"),
        ]
    },
    {
        "name": "The Burger Joint", "cuisine": "american", "price_range": 1,
        "location": "Jayanagar, Bangalore", "address": "11th Main, 4th Block, Jayanagar, Bangalore 560041",
        "description": "Classic American smash burgers, crispy fries, and thick milkshakes. Simple, honest, and incredibly delicious.",
        "tags": "burgers, fries, milkshakes, casual, quick-service, takeaway",
        "phone": "+91-80-2664-7788", "opening_hours": "Mon–Sun 10:00 AM – 12:00 AM",
        "swiggy_url": "https://www.swiggy.com/restaurants/the-burger-joint-jayanagar",
        "zomato_url": "https://www.zomato.com/bangalore/the-burger-joint-jayanagar",
        "uber_eats_url": "https://www.ubereats.com/store/the-burger-joint-bangalore",
        "google_maps_url": "https://maps.google.com/?q=The+Burger+Joint+Jayanagar+Bangalore",
        "status": "active",
        "reviews": [
            ("Zack M.", 5, "Best smash burger in the city! Crispy edges, juicy patty, perfect bun. The fries are incredible too!"),
            ("Amy N.", 4, "Fantastic milkshakes and solid burgers. Great value for the price."),
            ("Brian O.", 5, "Simple menu executed perfectly. The double smash is a masterpiece. Highly recommend!"),
            ("Chloe P.", 2, "Burgers were okay but nothing special. The wait was unreasonably long for fast food."),
            ("Derek Q.", 4, "Consistently great. My go-to spot for a quick, satisfying meal."),
        ]
    },
    {
        "name": "Thai Orchid", "cuisine": "thai", "price_range": 2,
        "location": "Whitefield, Bangalore", "address": "ITPL Main Road, Whitefield, Bangalore 560066",
        "description": "Traditional Thai cuisine with fragrant curries, fresh pad thai, and exotic desserts. Garden dining available.",
        "tags": "curry, pad-thai, vegetarian, garden-dining, spicy, thai",
        "phone": "+91-80-6677-8899", "opening_hours": "Mon–Sun 11:00 AM – 10:00 PM",
        "swiggy_url": "https://www.swiggy.com/restaurants/thai-orchid-whitefield",
        "zomato_url": "https://www.zomato.com/bangalore/thai-orchid-whitefield",
        "uber_eats_url": "https://www.ubereats.com/store/thai-orchid-bangalore",
        "google_maps_url": "https://maps.google.com/?q=Thai+Orchid+Whitefield+Bangalore",
        "status": "active",
        "reviews": [
            ("Elena R.", 5, "The green curry is the best I've ever tasted! Perfectly balanced with coconut milk and fresh herbs."),
            ("Felix S.", 4, "Wonderful pad thai and great atmosphere. The garden seating is lovely."),
            ("Gina T.", 5, "Authentic Thai flavors! The tom yum soup was incredibly fragrant and the mango sticky rice was divine."),
            ("Hans U.", 3, "Decent food, bit too sweet for my taste. Service was friendly though."),
            ("Iris V.", 4, "Love this place! Great vegetarian options and the papaya salad is refreshing."),
        ]
    },
    {
        "name": "Mediterranean Breeze", "cuisine": "mediterranean", "price_range": 3,
        "location": "Lavelle Road, Bangalore", "address": "Lavelle Road, Ashok Nagar, Bangalore 560025",
        "description": "Fresh Mediterranean cuisine with rooftop views. Specializing in grilled seafood, mezze platters, and fresh-baked pita.",
        "tags": "seafood, mezze, healthy, rooftop, wine, grills, hummus",
        "phone": "+91-80-4141-5252", "opening_hours": "Mon–Sun 12:00 PM – 10:30 PM",
        "swiggy_url": "https://www.swiggy.com/restaurants/mediterranean-breeze-lavelle-road",
        "zomato_url": "https://www.zomato.com/bangalore/mediterranean-breeze-lavelle-road",
        "uber_eats_url": "", "google_maps_url": "https://maps.google.com/?q=Mediterranean+Breeze+Lavelle+Road+Bangalore",
        "status": "active",
        "reviews": [
            ("James W.", 5, "The mezze platter was extraordinary! Hummus, baba ganoush, and falafel all made fresh. Stunning rooftop view!"),
            ("Kate X.", 4, "Beautiful ambiance and fresh seafood. The grilled octopus was perfectly cooked."),
            ("Leo Y.", 5, "Exceptional dining experience. The lamb kebabs were perfectly spiced and the baklava was outstanding."),
            ("Maria Z.", 3, "Good food but average service. The view makes up for it."),
            ("Nick A.", 4, "Fresh ingredients and clean flavors. Great healthy options. Will return!"),
        ]
    },
    {
        "name": "Café de Paris", "cuisine": "french", "price_range": 4,
        "location": "Cunningham Road, Bangalore", "address": "25 Cunningham Road, Vasanth Nagar, Bangalore 560052",
        "description": "Elegant French bistro serving classic Parisian cuisine. From croissants to coq au vin, everything made with passion.",
        "tags": "fine-dining, romantic, wine, croissants, elegant, brunch",
        "phone": "+91-80-2226-3344", "opening_hours": "Tue–Sun 7:00 AM – 10:00 PM",
        "swiggy_url": "", "zomato_url": "https://www.zomato.com/bangalore/cafe-de-paris-cunningham-road",
        "uber_eats_url": "", "google_maps_url": "https://maps.google.com/?q=Cafe+de+Paris+Cunningham+Road+Bangalore",
        "status": "active",
        "reviews": [
            ("Olivia B.", 5, "The most authentic French experience outside Paris! The croissants are buttery perfection and the coq au vin was sublime."),
            ("Paul C.", 4, "Excellent French onion soup and perfectly done duck confit. Lovely, refined atmosphere."),
            ("Quinn D.", 5, "Absolutely magnificent! The sommelier's wine pairing recommendations were spot on. Pure elegance."),
            ("Rose E.", 2, "Very expensive for average food. Not worth the hype in my opinion."),
            ("Steve F.", 4, "Classic, refined French dining. The crème brûlée was flawless."),
        ]
    },
    {
        "name": "Seoul Kitchen", "cuisine": "korean", "price_range": 2,
        "location": "Church Street, Bangalore", "address": "Church Street, Brigade Road Area, Bangalore 560001",
        "description": "Authentic Korean BBQ and traditional home-style cooking. Table grills, fermented kimchi aged in-house.",
        "tags": "bbq, kimchi, table-grill, sharing, casual, korean",
        "phone": "+91-80-4099-1234", "opening_hours": "Mon–Sun 11:00 AM – 12:00 AM",
        "swiggy_url": "https://www.swiggy.com/restaurants/seoul-kitchen-church-street",
        "zomato_url": "https://www.zomato.com/bangalore/seoul-kitchen-church-street",
        "uber_eats_url": "https://www.ubereats.com/store/seoul-kitchen-bangalore",
        "google_maps_url": "https://maps.google.com/?q=Seoul+Kitchen+Church+Street+Bangalore",
        "status": "active",
        "reviews": [
            ("Tanya G.", 5, "The Korean BBQ experience here is phenomenal! High-quality meats and the kimchi is outstanding."),
            ("Ursula H.", 5, "Best bibimbap in the city! Fresh vegetables and perfectly seasoned rice. Incredible value."),
            ("Vincent I.", 4, "Great table grill experience. The bulgogi melted in my mouth. Fun and interactive dining."),
            ("Wendy J.", 3, "Service was slow and the ventilation for the grills wasn't great. Food was good though."),
            ("Xavier K.", 5, "Authentic Korean flavors! The tteokbokki and japchae were exceptional. Highly recommend!"),
        ]
    },
]


class Command(BaseCommand):
    help = 'Seed the database with sample restaurants, reviews and delivery links'

    def handle(self, *args, **kwargs):
        from recommendations.sentiment_analyzer import SentimentAnalyzer
        sa = SentimentAnalyzer()
        rec = ContentBasedRecommender()

        Restaurant.objects.all().delete()
        self.stdout.write('Cleared existing data')

        for data in RESTAURANTS:
            restaurant = Restaurant.objects.create(
                name=data['name'], cuisine=data['cuisine'],
                price_range=data['price_range'], location=data['location'],
                address=data.get('address', ''), description=data['description'],
                tags=data['tags'], phone=data['phone'],
                opening_hours=data['opening_hours'], status=data.get('status', 'active'),
                swiggy_url=data.get('swiggy_url', ''),
                zomato_url=data.get('zomato_url', ''),
                uber_eats_url=data.get('uber_eats_url', ''),
                google_maps_url=data.get('google_maps_url', ''),
            )
            for reviewer, rating, text in data['reviews']:
                result = sa.analyze(text)
                Review.objects.create(
                    restaurant=restaurant, reviewer_name=reviewer,
                    rating=rating, text=text,
                    sentiment=result['sentiment'], sentiment_score=result['score']
                )
            rec.update_restaurant_sentiment(restaurant)
            delivery = []
            if restaurant.swiggy_url: delivery.append('Swiggy')
            if restaurant.zomato_url: delivery.append('Zomato')
            if restaurant.uber_eats_url: delivery.append('Uber Eats')
            d_str = ', '.join(delivery) if delivery else 'Dine-in only'
            self.stdout.write(f'  ✓ {restaurant.name} | {restaurant.avg_rating}★ | {d_str}')

        self.stdout.write(self.style.SUCCESS(f'\nSeeded {len(RESTAURANTS)} restaurants with delivery CTAs!'))
