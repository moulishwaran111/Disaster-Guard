"""
Comprehensive disaster knowledge base.
Contains emergency contacts, safety guidelines, relief info, and first aid
for floods, earthquakes, cyclones, and fires.
"""

# ──────────────────────────────────────────────
# EMERGENCY CONTACTS
# ──────────────────────────────────────────────

EMERGENCY_CONTACTS = {
    "general": [
        {"name": "National Emergency Number", "number": "112", "description": "Unified emergency helpline for police, fire, and ambulance", "available": "24/7"},
        {"name": "Police", "number": "100", "description": "Police emergency helpline", "available": "24/7"},
        {"name": "Fire Brigade", "number": "101", "description": "Fire emergency helpline", "available": "24/7"},
        {"name": "Ambulance", "number": "102", "description": "Medical emergency helpline", "available": "24/7"},
        {"name": "Disaster Management (NDRF)", "number": "1078", "description": "National Disaster Response Force helpline", "available": "24/7"},
        {"name": "Women Helpline", "number": "1091", "description": "Women safety emergency helpline", "available": "24/7"},
        {"name": "Child Helpline", "number": "1098", "description": "Child emergency helpline", "available": "24/7"},
    ],
    "flood": [
        {"name": "NDRF Control Room", "number": "011-24363260", "description": "National Disaster Response Force flood rescue", "available": "24/7"},
        {"name": "Central Water Commission", "number": "011-26109590", "description": "Flood forecasting and water level alerts", "available": "Office hours"},
        {"name": "Indian Red Cross", "number": "011-23711551", "description": "Flood relief and rescue operations", "available": "24/7"},
        {"name": "Coast Guard (Flood Rescue)", "number": "1554", "description": "Coastal & inland flood rescue", "available": "24/7"},
    ],
    "earthquake": [
        {"name": "India Meteorological Dept", "number": "011-24611842", "description": "Seismological monitoring & alerts", "available": "24/7"},
        {"name": "NDMA Control Room", "number": "011-26701728", "description": "National Disaster Management Authority", "available": "24/7"},
        {"name": "Building Safety Helpline", "number": "011-23438252", "description": "Post-earthquake structural safety assessment", "available": "Office hours"},
    ],
    "cyclone": [
        {"name": "IMD Cyclone Warning", "number": "011-24631913", "description": "Cyclone tracking and early warnings", "available": "24/7"},
        {"name": "Indian Coast Guard", "number": "1554", "description": "Maritime rescue during cyclones", "available": "24/7"},
        {"name": "NDRF Helpline", "number": "011-24363260", "description": "Cyclone rescue and relief coordination", "available": "24/7"},
    ],
    "fire": [
        {"name": "Fire Brigade", "number": "101", "description": "Immediate fire response", "available": "24/7"},
        {"name": "Forest Fire Helpline", "number": "1926", "description": "Forest fire reporting and response", "available": "24/7"},
        {"name": "Gas Leak Emergency", "number": "1906", "description": "Gas leak related fire emergencies", "available": "24/7"},
    ],
}

# ──────────────────────────────────────────────
# SAFETY GUIDELINES
# ──────────────────────────────────────────────

SAFETY_GUIDELINES = {
    "flood": {
        "before": [
            "Monitor weather forecasts and flood warnings from IMD regularly",
            "Prepare an emergency kit: water, food, medications, flashlight, radio, documents",
            "Know your area's flood risk and evacuation routes",
            "Move important documents and valuables to higher ground",
            "Keep your mobile phone charged and emergency numbers saved",
            "Store drinking water in clean containers",
            "Ensure proper drainage around your home",
            "Keep a battery-powered or hand-crank radio for weather updates",
        ],
        "during": [
            "🚨 Move to higher ground IMMEDIATELY if water levels rise",
            "Do NOT walk, swim, or drive through flood waters — 6 inches can knock you down",
            "Avoid contact with flood water — it may be contaminated or electrically charged",
            "Turn off electricity, gas, and water utilities if instructed",
            "If trapped, go to the highest level — do NOT enter a closed attic (you may get trapped by rising water)",
            "Signal for help from the roof if needed — wave bright cloth or use flashlight",
            "Avoid bridges over fast-moving water",
            "Keep children and elderly in safest area of the building",
        ],
        "after": [
            "Return home only when authorities declare it safe",
            "Avoid walking or driving through flood waters — hidden debris and open manholes",
            "Clean and disinfect everything that got wet — floodwater carries diseases",
            "Check for structural damage before entering buildings",
            "Watch for snakes, insects, and other animals displaced by flooding",
            "Boil water before drinking until authorities confirm water safety",
            "Report downed power lines and broken gas/water mains",
            "Document damage with photos for insurance claims",
        ],
    },
    "earthquake": {
        "before": [
            "Identify safe spots in each room: under sturdy furniture, against interior walls",
            "Secure heavy furniture, water heaters, and appliances to walls",
            "Practice DROP, COVER, HOLD ON drills with your family",
            "Keep an earthquake emergency kit readily accessible",
            "Know how to turn off gas, water, and electricity",
            "Ensure your building meets earthquake safety codes",
            "Keep heavy objects on lower shelves",
            "Have a family communication and reunion plan",
        ],
        "during": [
            "🚨 DROP to the ground, take COVER under sturdy furniture, HOLD ON",
            "Stay INSIDE if indoors — do NOT run outside during shaking",
            "Stay AWAY from windows, exterior walls, heavy furniture that could fall",
            "If in bed, stay there and protect your head with a pillow",
            "If outdoors, move to an open area AWAY from buildings, power lines, trees",
            "If driving, stop safely and stay in the vehicle — avoid bridges, overpasses",
            "If in a crowded place, do NOT rush for exits — take cover",
            "If near the coast after strong shaking, move to higher ground (tsunami risk)",
        ],
        "after": [
            "Expect aftershocks — be ready to DROP, COVER, HOLD ON again",
            "Check yourself and others for injuries — provide first aid",
            "Check for gas leaks (smell, hissing sound) — if found, leave immediately and call fire dept",
            "Inspect your home for structural damage before re-entering",
            "Do NOT use elevators",
            "Stay away from damaged buildings",
            "Use text messages instead of phone calls to keep lines open for emergencies",
            "Listen to official instructions via radio or authorities",
        ],
    },
    "cyclone": {
        "before": [
            "Monitor IMD cyclone bulletins and warnings regularly",
            "Board up windows and secure outdoor objects that could become projectiles",
            "Prepare emergency supplies for at least 3 days",
            "Know your area's storm surge risk and evacuation routes",
            "Fill vehicles with fuel; charge all devices",
            "Move to a cyclone shelter if authorities advise evacuation",
            "Store important documents in waterproof bags",
            "Trim weak branches from trees near your house",
        ],
        "during": [
            "🚨 Stay INDOORS in the strongest part of the building, away from windows",
            "If in a cyclone shelter, follow all instructions from shelter management",
            "Turn off all electricity to avoid short circuits",
            "Do NOT go outside during the eye of the cyclone — the storm WILL return",
            "Stay away from coastal areas — storm surge is extremely dangerous",
            "Use mattresses or heavy blankets for protection against flying debris",
            "If the building starts to break apart, shelter under a sturdy table or staircase",
            "Keep listening to radio/phone for updates",
        ],
        "after": [
            "Wait for official all-clear before going outside",
            "Watch for downed power lines, damaged bridges, and flooded roads",
            "Check for injured or trapped people ­— help if you can do so safely",
            "Avoid damaged buildings — they may collapse",
            "Beware of snakes and other animals in flood debris",
            "Boil water before use until water safety is confirmed",
            "Clear debris carefully — watch for sharp objects and unstable structures",
            "Contact your insurance company to file damage claims",
        ],
    },
    "fire": {
        "before": [
            "Install smoke detectors on every level of your home — test monthly",
            "Keep fire extinguishers accessible and learn how to use them (PASS technique)",
            "Plan and practice two escape routes from every room",
            "Never leave cooking, candles, or heaters unattended",
            "Store flammable materials away from heat sources",
            "Keep electrical wiring in good condition — replace damaged cords",
            "Teach children that fire is dangerous — matches and lighters are tools, not toys",
            "Keep a fire blanket in the kitchen",
        ],
        "during": [
            "🚨 GET OUT immediately — do NOT try to save belongings",
            "Crawl LOW under smoke — smoke rises, cleaner air is near the floor",
            "Feel doors before opening — if hot, use an alternate route",
            "Close doors behind you to slow the fire's spread",
            "If clothes catch fire: STOP, DROP, and ROLL",
            "Never use elevators during a fire",
            "If trapped, seal door cracks with wet cloth and signal from a window",
            "Call 101 (Fire Brigade) once you are SAFELY outside",
        ],
        "after": [
            "Do NOT re-enter the building until fire department declares it safe",
            "Watch for smoldering debris and hotspots that could reignite",
            "Check for structural damage — weakened floors, walls, roof",
            "Discard food, medicine, and water exposed to heat, smoke, or fire chemicals",
            "Contact your insurance company immediately",
            "Seek medical attention for burns, smoke inhalation, or injuries",
            "Arrange temporary housing if needed — Red Cross can help",
            "Keep records of all damaged property for claims",
        ],
    },
}

# ──────────────────────────────────────────────
# RELIEF INFORMATION
# ──────────────────────────────────────────────

RELIEF_INFO = {
    "flood": {
        "shelters": [
            "Contact your local District Magistrate's office for nearest flood relief camps",
            "Schools, community halls, and government buildings are designated shelters",
            "NDRF sets up temporary relief camps in severely affected areas",
            "Indian Red Cross provides emergency shelter and supplies",
        ],
        "aid": [
            "NDRF provides rescue boats and evacuation assistance",
            "State government distributes relief supplies: food, water, medicine",
            "PM National Relief Fund: donate or request aid at pmnrf.gov.in",
            "NGOs like UNICEF, Save the Children active in major flood zones",
        ],
        "resources": [
            "Clean water purification tablets available at relief camps",
            "Medical camps set up for waterborne disease prevention",
            "Temporary ration distribution by civil supplies department",
            "Psycho-social support available through NIMHANS helpline: 080-46110007",
        ],
    },
    "earthquake": {
        "shelters": [
            "Open grounds, parks, and stadiums serve as emergency gathering points",
            "Government-designated relief camps for displaced families",
            "Army/NDRF set up temporary shelters with basic facilities",
            "Contact local administration or dial 1078 for shelter locations",
        ],
        "aid": [
            "NDRF deploys search and rescue teams with specialized equipment",
            "Army and paramilitary forces assist in major earthquake relief",
            "International aid (UN, Red Cross) mobilized for major earthquakes",
            "State disaster relief fund provides financial assistance to affected families",
        ],
        "resources": [
            "Structural engineers deployed for building safety assessment",
            "Temporary medical facilities set up near affected areas",
            "Government compensation for damaged houses (SDRF/NDRF funds)",
            "Trauma counseling available through mental health helplines",
        ],
    },
    "cyclone": {
        "shelters": [
            "Cyclone shelters along coastal areas — multi-purpose buildings on stilts",
            "Government school buildings designated as temporary shelters",
            "NDRF pre-positions teams in predicted landfall areas",
            "Coastal community evacuation to inland relief camps",
        ],
        "aid": [
            "Navy and Coast Guard deployed for maritime and coastal rescue",
            "State government provides immediate relief: food, water, tarps",
            "Electricity and telecom restoration teams deployed post-cyclone",
            "Insurance fast-track claims for cyclone-damaged properties",
        ],
        "resources": [
            "Emergency food and water distribution by civil supplies",
            "Medical teams for injuries and disease prevention",
            "Debris clearance by NDRF and state disaster response teams",
            "Financial assistance through state and national relief funds",
        ],
    },
    "fire": {
        "shelters": [
            "Temporary accommodations arranged by local municipal authorities",
            "Red Cross provides emergency shelter kits for fire victims",
            "Community centers and religious institutions offer temporary refuge",
            "Contact local fire station or district administration for housing help",
        ],
        "aid": [
            "Fire department provides immediate firefighting and rescue",
            "State government provides ex-gratia aid for fire casualties",
            "Free medical treatment at government hospitals for fire injuries",
            "NGOs provide clothing, household items to fire-affected families",
        ],
        "resources": [
            "Burns treatment centers: Safdarjung Hospital, Victoria Hospital, etc.",
            "Insurance company fast-track process for fire damage claims",
            "Municipal corporation assists with rebuilding permits",
            "Psycho-social support for fire trauma victims",
        ],
    },
}

# ──────────────────────────────────────────────
# FIRST AID
# ──────────────────────────────────────────────

FIRST_AID = {
    "flood": [
        "🩹 Treat cuts and wounds immediately — flood water causes infections",
        "💊 Provide ORS (Oral Rehydration Solution) for dehydration",
        "🤒 Watch for symptoms of waterborne diseases: diarrhea, cholera, typhoid",
        "🐍 For snake/insect bites: keep the person calm, immobilize the limb, seek medical help",
        "🫁 For drowning: clear airway, begin CPR if not breathing, call 102",
        "🧤 Avoid direct contact with contaminated water — use gloves if possible",
        "💧 Provide only clean/boiled water and packaged food",
    ],
    "earthquake": [
        "🩹 Apply pressure to bleeding wounds with clean cloth",
        "🦴 Do NOT move people with suspected spinal injuries — wait for professionals",
        "🩸 For crush injuries: do NOT remove heavy objects quickly (crush syndrome risk)",
        "🫁 Begin CPR if the person is not breathing and you are trained",
        "🤕 For head injuries: keep the person still and conscious, monitor breathing",
        "💊 Provide basic pain relief if available — avoid blood thinners",
        "🧣 Splint broken bones with stiff material and cloth strips",
    ],
    "cyclone": [
        "🩹 Treat cuts from debris — clean thoroughly and bandage",
        "💧 Provide clean water and rehydration solutions",
        "🤕 For head injuries from flying objects: apply cold compress, monitor consciousness",
        "🫁 For drowning (storm surge): clear airway, begin rescue breathing",
        "⚡ For electrical injuries: do NOT touch the person if still in contact with a live wire",
        "🦴 Splint fractures and immobilize injured limbs",
        "🩺 Seek professional medical help as soon as possible",
    ],
    "fire": [
        "🔥 For minor burns: cool under running water for 10+ minutes — do NOT use ice",
        "🩹 Cover burns with clean, non-fluffy material (cling film works well)",
        "❌ Do NOT apply butter, toothpaste, or home remedies on burns",
        "🫁 For smoke inhalation: move to fresh air, monitor breathing, give oxygen if available",
        "👕 If clothing is on fire: STOP, DROP, and ROLL — smother flames with a blanket",
        "💊 Give pain relief medication if conscious and not allergic",
        "🏥 For severe burns (blistering, charring): call 102 immediately — do NOT remove stuck clothing",
    ],
}

# ──────────────────────────────────────────────
# DISASTER DESCRIPTIONS
# ──────────────────────────────────────────────

DISASTER_INFO = {
    "flood": {
        "title": "Floods",
        "icon": "🌊",
        "description": "Floods are the most common natural disaster, caused by overflowing rivers, heavy rainfall, storm surges, or dam failures. India experiences severe flooding during the monsoon season (June–September), affecting millions annually.",
        "risk_areas": "Assam, Bihar, West Bengal, Uttar Pradesh, Kerala, Mumbai, Chennai — river basins and low-lying coastal areas",
        "warning_signs": ["Continuous heavy rainfall", "Rising water levels in rivers/dams", "IMD heavy rain warnings", "Water seeping into basements"],
    },
    "earthquake": {
        "title": "Earthquakes",
        "icon": "🏚️",
        "description": "Earthquakes are sudden shaking of the ground caused by tectonic plate movements. India lies on the Indian tectonic plate, making northern and northeastern regions highly seismic. Earthquakes cannot be predicted but preparedness saves lives.",
        "risk_areas": "Seismic Zone V (highest risk): Kashmir, Northeast India, Kutch. Zone IV: Delhi-NCR, Bihar, Himalayan regions",
        "warning_signs": ["No reliable warning signs exist", "Foreshocks (smaller quakes) may precede larger ones", "Animals may behave unusually", "Ground rumbling sound"],
    },
    "cyclone": {
        "title": "Cyclones",
        "icon": "🌀",
        "description": "Tropical cyclones are intense storms with wind speeds exceeding 119 km/h, bringing heavy rain, storm surges, and destructive winds. India's east coast (Bay of Bengal) is more cyclone-prone than the west coast.",
        "risk_areas": "Odisha, Andhra Pradesh, Tamil Nadu, West Bengal, Gujarat — coastal districts within 100km of the sea",
        "warning_signs": ["IMD cyclone warnings and bulletins", "Falling barometric pressure", "Increasing wind speeds", "Unusual ocean behavior (receding water)"],
    },
    "fire": {
        "title": "Fires",
        "icon": "🔥",
        "description": "Fires can be residential, industrial, or forest fires. India sees frequent fires due to electrical faults, cooking accidents, industrial hazards, and dry season forest fires. Quick response is critical — fire doubles in size every 60 seconds.",
        "risk_areas": "Dense urban areas, industrial zones, forests of Uttarakhand/Himachal Pradesh/Northeast during dry season",
        "warning_signs": ["Smoke or unusual smell", "Flickering lights (electrical fire)", "Unusual heat from walls or doors", "Dry, windy weather (forest fire risk)"],
    },
}


def get_contacts(disaster_type: str) -> list:
    """Get emergency contacts for a disaster type (includes general contacts)."""
    contacts = EMERGENCY_CONTACTS.get("general", []).copy()
    specific = EMERGENCY_CONTACTS.get(disaster_type, [])
    contacts.extend(specific)
    return contacts


def get_safety(disaster_type: str) -> dict:
    """Get safety guidelines for a disaster type."""
    return SAFETY_GUIDELINES.get(disaster_type, {})


def get_relief(disaster_type: str) -> dict:
    """Get relief information for a disaster type."""
    return RELIEF_INFO.get(disaster_type, {})


def get_first_aid(disaster_type: str) -> list:
    """Get first aid guidelines for a disaster type."""
    return FIRST_AID.get(disaster_type, [])


def get_disaster_info(disaster_type: str) -> dict:
    """Get general information about a disaster type."""
    return DISASTER_INFO.get(disaster_type, {})
