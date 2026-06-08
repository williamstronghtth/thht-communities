// Town data for all communities served by The Hoover Home Team
// Coordinates used for Google Places Nearby Search center point

const TOWNS = [
  // --- New Hampshire ---
  {
    slug: 'hollis-nh',
    name: 'Hollis',
    state: 'NH',
    region: 'Southern New Hampshire',
    lat: 42.7431,
    lng: -71.5912,
    radius: 5000,
    hero: 'A charming New England town with rural character and top-rated schools.',
    about: 'Hollis is a picturesque town in Hillsborough County known for its apple orchards, horse farms, and strong sense of community. With a population of around 8,000, it offers a peaceful small-town lifestyle just minutes from the amenities of Nashua. The town consistently ranks among New Hampshire\'s best places to live, thanks to its excellent school district and well-preserved historic center.',
    highlights: ['Top-rated school district', 'Apple orchards & farms', 'Historic town center', 'Low property tax rate']
  },
  {
    slug: 'amherst-nh',
    name: 'Amherst',
    state: 'NH',
    region: 'Southern New Hampshire',
    lat: 42.8612,
    lng: -71.6070,
    radius: 5000,
    hero: 'An award-winning community with scenic beauty and excellent schools.',
    about: 'Amherst is a quintessential New England town in southern New Hampshire, known for its tree-lined village green, colonial architecture, and vibrant community spirit. Home to about 11,000 residents, Amherst offers a blend of rural charm and suburban convenience. The Souhegan Valley Regional School District provides outstanding education, and the town\'s conservation lands offer miles of trails for hiking and nature walks.',
    highlights: ['Village green & colonial charm', 'Souhegan Valley schools', 'Conservation trails', 'Active community events']
  },
  {
    slug: 'mont-vernon-nh',
    name: 'Mont Vernon',
    state: 'NH',
    region: 'Southern New Hampshire',
    lat: 42.8948,
    lng: -71.6712,
    radius: 4000,
    hero: 'A quiet hilltop village with breathtaking views and tight-knit community.',
    about: 'Mont Vernon is a small, scenic town perched in the hills of southern New Hampshire. With a population of around 2,500, it offers a truly rural New England experience — stone walls, old-growth forests, and panoramic mountain views. The town is known for its annual Mont Vernon Day celebration and the Daland Memorial Library. Residents enjoy the privacy of large lots while remaining close to Milford and Amherst for shopping and dining.',
    highlights: ['Mountain views', 'Rural character', 'Mont Vernon Day', 'Large residential lots']
  },
  {
    slug: 'milford-nh',
    name: 'Milford',
    state: 'NH',
    region: 'Southern New Hampshire',
    lat: 42.8356,
    lng: -71.6489,
    radius: 5000,
    hero: 'The Granite Town — a vibrant community with a thriving downtown.',
    about: 'Milford, known as "The Granite Town," is a lively community of about 16,000 in the Souhegan Valley. Its walkable downtown features locally owned shops, restaurants, and the historic Milford Town Hall Theatre. The Souhegan River runs through the heart of town, offering scenic parks and kayaking. Milford balances small-town charm with modern amenities, making it one of southern New Hampshire\'s most sought-after communities.',
    highlights: ['Walkable downtown', 'Souhegan River recreation', 'Town Hall Theatre', 'Locally owned shops']
  },
  {
    slug: 'nashua-nh',
    name: 'Nashua',
    state: 'NH',
    region: 'Southern New Hampshire',
    lat: 42.7654,
    lng: -71.4676,
    radius: 8000,
    hero: 'New Hampshire\'s second-largest city — twice named "Best Place to Live in America."',
    about: 'Nashua is a dynamic city of nearly 90,000 residents, consistently ranked among the best places to live in the United States. Located along the Merrimack River, Nashua offers a thriving arts scene, diverse dining, excellent healthcare at St. Joseph Hospital, and a strong job market anchored by tech and defense companies. The city combines urban amenities with New Hampshire\'s tax-free shopping and no income tax advantage.',
    highlights: ['No sales or income tax', 'Diverse dining scene', 'Arts & culture district', 'Strong job market']
  },
  // --- Florida ---
  {
    slug: 'port-orange-fl',
    name: 'Port Orange',
    state: 'FL',
    region: 'Central Florida Coast',
    lat: 29.1383,
    lng: -80.9956,
    radius: 6000,
    hero: 'A family-friendly coastal city with top schools and year-round sunshine.',
    about: 'Port Orange is a thriving city of about 65,000 on Florida\'s Atlantic coast, just south of Daytona Beach. Known for its excellent schools, safe neighborhoods, and beautiful parks, Port Orange is a top choice for families relocating to Central Florida. Spruce Creek, one of the nation\'s premier fly-in communities, calls Port Orange home. The city offers easy access to beaches, the Intracoastal Waterway, and I-95 for commuters.',
    highlights: ['Top-rated schools', 'Spruce Creek fly-in community', 'Dunlawton Sugar Mill Gardens', 'Beach access']
  },
  {
    slug: 'daytona-beach-fl',
    name: 'Daytona Beach',
    state: 'FL',
    region: 'Central Florida Coast',
    lat: 29.2108,
    lng: -81.0228,
    radius: 8000,
    hero: 'The World\'s Most Famous Beach — motorsports, culture, and coastal living.',
    about: 'Daytona Beach is an iconic Florida destination known worldwide for its hard-packed sand beach, the Daytona International Speedway, and Bike Week. Beyond the tourism, Daytona Beach is home to a growing residential community of about 75,000, with an emerging downtown arts district, Embry-Riddle Aeronautical University, and a revitalized riverfront. Affordable real estate and no state income tax make it attractive for both families and retirees.',
    highlights: ['23 miles of beaches', 'Daytona International Speedway', 'Emerging arts district', 'No state income tax']
  },
  {
    slug: 'ormond-beach-fl',
    name: 'Ormond Beach',
    state: 'FL',
    region: 'Central Florida Coast',
    lat: 29.2858,
    lng: -81.0559,
    radius: 6000,
    hero: 'The Birthplace of Speed — upscale coastal living north of Daytona.',
    about: 'Ormond Beach, known as "The Birthplace of Speed" for its early automobile racing history, is an upscale coastal community of about 45,000 just north of Daytona Beach. The city offers pristine beaches, the scenic Ormond Scenic Loop, Tomoka State Park, and a charming Granada Boulevard shopping district. With its blend of natural beauty, history, and modern conveniences, Ormond Beach attracts families and professionals seeking a quieter alternative to Daytona.',
    highlights: ['Ormond Scenic Loop', 'Tomoka State Park', 'Granada Blvd shops', 'Upscale neighborhoods']
  }
];

const PLACE_CATEGORIES = [
  { id: 'dining', label: 'Dining', icon: '🍽️', types: ['restaurant'] },
  { id: 'coffee', label: 'Coffee', icon: '☕', types: ['cafe'] },
  { id: 'shopping', label: 'Shopping', icon: '🛍️', types: ['shopping_mall', 'clothing_store', 'home_goods_store'] },
  { id: 'parks', label: 'Parks', icon: '🌳', types: ['park'] },
  { id: 'schools', label: 'Schools', icon: '🎓', types: ['school', 'primary_school', 'secondary_school'] },
  { id: 'beauty', label: 'Beauty & Wellness', icon: '💆', types: ['beauty_salon', 'spa', 'hair_care'] }
];

const REGIONS = [...new Set(TOWNS.map(t => t.region))];

module.exports = { TOWNS, PLACE_CATEGORIES, REGIONS };
