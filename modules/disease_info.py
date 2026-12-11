"""
Comprehensive Plant Disease Knowledge Base and Agronomic Treatment Guidance.
Provides verified disease overviews, etiology, symptoms, cultural controls,
biological interventions, and pesticide/fungicide chemical categories for:
1. Healthy Tomato Foliage
2. Tomato Early Blight (Alternaria solani)
3. Tomato Late Blight (Phytophthora infestans)
4. Tomato Bacterial Spot (Xanthomonas campestris pv. vesicatoria)
5. Tomato Leaf Mold (Passalora fulva / Cladosporium fulvum)
6. Tomato Septoria Leaf Spot (Septoria lycopersici)
7. Tomato Spider Mites (Tetranychus urticae)
8. Tomato Target Spot (Corynespora cassiicola)
9. Tomato Mosaic Virus (ToMV)
10. Tomato Yellow Leaf Curl Virus (TYLCV)
"""

DISEASE_DATABASE = {
    "Tomato___healthy": {
        "common_name": "Healthy Tomato Foliage",
        "scientific_name": "Solanum lycopersicum",
        "pathogen_type": "None (Healthy Vegetative Tissue)",
        "is_healthy": True,
        "overview": "The leaf specimen exhibits optimal physiological vigor with uniform chlorophyll distribution, intact cellular architecture, and no detectable pathogenic lesions or stress markers.",
        "causes": "Optimal environmental balance: adequate solar radiation, balanced N-P-K nutrition, proper soil drainage, and absence of foliar pathogens.",
        "symptoms": [
            "Uniform vibrant green coloration across blade.",
            "Smooth or naturally serrated leaflet margins without necrotic curling.",
            "Clean, unblemished primary and lateral venation.",
            "Turgid petiole structure with absence of chlorotic spots."
        ],
        "visible_markers": "Vibrant green chlorophyll tone, clean leaf blade perimeter, intact cellular texture, zero necrotic spotting.",
        "affected_parts": "None (Plant is in prime physiological health).",
        "conditions": "Moderate temperatures (20°C–26°C), relative humidity 50%–70%, well-drained loam soil (pH 6.2–6.8), adequate airflow.",
        "immediate_actions": [
            "No chemical or corrective fungicide spray required.",
            "Maintain standard scouting schedule (inspect foliage twice weekly).",
            "Ensure pruning tools are sanitized before routine suckering."
        ],
        "cultural_practices": [
            "Maintain drip or furrow irrigation to keep foliage dry.",
            "Apply organic mulch (straw or plastic) to prevent soil-borne spore splash.",
            "Ensure 45–60 cm inter-plant spacing to maximize canopy ventilation."
        ],
        "prevention_methods": [
            "Use certified pathogen-free seeds or nursery transplants.",
            "Practice 3-year crop rotation with non-solanaceous crops (e.g., legumes, cereals).",
            "Maintain balanced fertilization; avoid excessive nitrogen that promotes overly lush, susceptible tissue."
        ],
        "biological_controls": [
            "Apply prophylactic beneficial microbes such as Bacillus subtilis or Trichoderma harzianum to the root zone to enhance systemic acquired resistance (SAR)."
        ],
        "chemical_classes": [
            "No chemical intervention needed. Maintain zero-spray status to conserve beneficial predatory insects and pollinators."
        ]
    },

    "Tomato___Early_blight": {
        "common_name": "Early Blight",
        "scientific_name": "Alternaria solani",
        "pathogen_type": "Fungal Ascomycete",
        "is_healthy": False,
        "overview": "Early Blight is a destructive foliar disease of tomatoes worldwide. It typically originates on older bottom leaves and progresses upward, producing distinctive target-like concentric rings.",
        "causes": "Infection by the airborne and soil-borne fungal pathogen Alternaria solani, which overwinters on solanaceous crop debris and volunteer weeds.",
        "symptoms": [
            "Dark brown to black circular lesions showing concentric rings ('target-board' pattern).",
            "Chlorotic yellow halo surrounding mature necrotic lesions.",
            "Premature defoliation starting from the lower canopy.",
            "Sunscald damage on fruit due to progressive leaf loss."
        ],
        "visible_markers": "Brown target-board concentric lesions bordered by yellow chlorosis on the leaf blade.",
        "affected_parts": "Older leaves initially, advancing to petioles, stems (collar rot in seedlings), and fruit calyx.",
        "conditions": "Warm temperatures (24°C–29°C), alternating wet and dry weather, heavy morning dews, and high relative humidity (>85%).",
        "immediate_actions": [
            "Carefully prune and bag heavily infected lower leaves; do not compost infected material.",
            "Halt overhead sprinkler irrigation immediately; switch to base drip irrigation.",
            "Activate targeted spraying nozzles on infected sectors to contain spore sporulation."
        ],
        "cultural_practices": [
            "Stake and trellis tomato vines to keep foliage well above moist soil.",
            "Strip bottom leaves (up to 30 cm from ground level) once fruit set begins.",
            "Plow under or destroy all crop residues immediately after harvest."
        ],
        "prevention_methods": [
            "Select resistant or tolerant tomato cultivars (e.g., Mountain Supreme, Defiant).",
            "Implement a strict 3- to 4-year crop rotation avoiding peppers, potatoes, and eggplants.",
            "Disinfect stakes, trellis wires, and pruning shears with 10% sodium hypochlorite solution."
        ],
        "biological_controls": [
            "Bio-fungicides containing Bacillus amyloliquefaciens (Strain D747) or Trichoderma viride.",
            "Neem seed kernel extract (NSKE 5%) or cold-pressed horticultural neem oil at early symptom appearance."
        ],
        "chemical_classes": [
            "Protectant contact fungicides: Chlorothalonil, Mancozeb, Copper Hydroxide.",
            "Translaminar / Systemic fungicides: Azoxystrobin (QoI), Difenoconazole (DMI), or Boscalid (SDHI)."
        ]
    },

    "Tomato___Late_blight": {
        "common_name": "Late Blight",
        "scientific_name": "Phytophthora infestans",
        "pathogen_type": "Oomycete Water Mold",
        "is_healthy": False,
        "overview": "Late Blight is an extremely aggressive, rapid-moving oomycete disease notorious for causing the historic Irish Potato Famine. Under conducive weather, it can devastate an entire tomato crop within 7–10 days.",
        "causes": "Sporangia and zoospores of Phytophthora infestans transported rapidly over miles by cool, damp wind currents and rain splash.",
        "symptoms": [
            "Irregular, pale green to water-soaked lesions that rapidly turn dark brown to purplish-black.",
            "Delicate white cottony fungal down/mildew on the undersides of leaves during humid mornings.",
            "Dark brown greasy necrotic lesions on stems and petioles.",
            "Firm, leathery, dark brown rot on green and ripe tomato fruit."
        ],
        "visible_markers": "Extensive dark, water-soaked necrotic blotches with pale margins and stem lesions.",
        "affected_parts": "All aerial vegetative organs: foliage, growing tips, petioles, stems, green fruit, and ripe fruit.",
        "conditions": "Cool to moderate temperatures (15°C–21°C), prolonged cloudiness, continuous leaf wetness (>10 hours), and relative humidity >90%.",
        "immediate_actions": [
            "Immediate quarantine: isolate affected rows to prevent airborne wind dispersion.",
            "Rogue and incinerate severely blighted plants immediately in sealed bags.",
            "Apply emergency targeted translaminar/systemic oomyceticide to contain field spread."
        ],
        "cultural_practices": [
            "Avoid planting near potato fields or unmonitored cull piles.",
            "Maximize sun exposure by orienting rows parallel to prevailing winds.",
            "Never allow overhead irrigation in overcast or cool weather."
        ],
        "prevention_methods": [
            "Plant late blight-resistant varieties (e.g., Mountain Magic, Plum Regal, Defiant Ph-R).",
            "Monitor regional late blight forecasting networks and disease alerts (e.g., BlightWatch).",
            "Eradicate nightshade volunteer weeds around the farm perimeter."
        ],
        "biological_controls": [
            "Preventive applications of copper octanoate (copper soap) or Bacillus subtilis.",
            "Bio-stimulants that trigger plant systemic acquired resistance (e.g., laminarin, harpin proteins)."
        ],
        "chemical_classes": [
            "Targeted oomyceticides: Cymoxanil + Mancozeb, Metalaxyl-M / Mefenoxam, Dimethomorph, Fluopicolide, or Mandipropamid."
        ]
    },

    "Tomato___Bacterial_spot": {
        "common_name": "Bacterial Spot",
        "scientific_name": "Xanthomonas campestris pv. vesicatoria (syn. X. euvesicatoria)",
        "pathogen_type": "Gram-negative Bacterium",
        "is_healthy": False,
        "overview": "Bacterial Spot is one of the most common and damaging bacterial foliar diseases of tomato and pepper, reducing photosynthetic area and causing severe fruit blemishes.",
        "causes": "Bacterial infection entering natural leaf openings (stomata, hydathodes) and micro-wounds created by wind-blown sand, insects, or pruning tools.",
        "symptoms": [
            "Small (2–3 mm), dark brown to black circular lesions, often greasy or water-soaked in appearance.",
            "Pronounced yellow chlorotic halos encircling mature lesions.",
            "Lesions coalesce on leaflet tips, causing margin necrosis and a ragged 'shot-hole' effect.",
            "Small, raised, scab-like blister spots on tomato fruits."
        ],
        "visible_markers": "Small peppered dark necrotic specks with distinct yellow chlorotic rings.",
        "affected_parts": "Leaves, petioles, blossoms, flower pedicels, and fruit skin.",
        "conditions": "High temperatures (24°C–30°C) coupled with frequent driving rainfall, overhead irrigation, and prolonged leaf wetness.",
        "immediate_actions": [
            "Cease all field cultivation or pruning activities while foliage is wet to prevent bacterial smearing.",
            "Disinfect hand tools and footwear before entering unaffected plots.",
            "Apply targeted copper-mancozeb bactericide spray on affected leaf zones."
        ],
        "cultural_practices": [
            "Use plastic mulching to suppress soil-to-leaf rain splashing.",
            "Eliminate overhead sprinkler irrigation completely; use drip tape exclusively.",
            "Incorporate crop residues deeply into the soil immediately post-harvest."
        ],
        "prevention_methods": [
            "Plant certified pathogen-free seeds treated with hot water (50°C for 25 minutes) or hydrochloric acid.",
            "Select resistant varieties containing hypersensitive resistance genes (e.g., Rx-1, Rx-2, Rx-3).",
            "Maintain minimum 2-year rotation with non-host crops."
        ],
        "biological_controls": [
            "Bacteriophage bio-treatments (targeted viral phages specific to Xanthomonas strains).",
            "Beneficial rhizobacteria such as Bacillus pumilus or Pseudomonas fluorescens."
        ],
        "chemical_classes": [
            "Fixed copper bactericides (Copper Hydroxide, Copper Oxychloride) combined with Mancozeb (enhances soluble copper bactericidal efficacy), or Acibenzolar-S-methyl (SAR inducer)."
        ]
    },

    "Tomato___Leaf_Mold": {
        "common_name": "Leaf Mold",
        "scientific_name": "Passalora fulva (syn. Cladosporium fulvum)",
        "pathogen_type": "Fungal Ascomycete",
        "is_healthy": False,
        "overview": "Leaf Mold is primarily a greenhouse and polytunnel disease, though it also thrives in humid field conditions. It causes velvety olive-green patches on leaf undersides and yellowing on the upper surface.",
        "causes": "Airborne conidia of Passalora fulva which germinate rapidly on wet leaves in high-humidity microclimates.",
        "symptoms": [
            "Diffuse, pale yellow chlorotic spots on the upper leaf surface with indistinct borders.",
            "Dense, velvety, olive-green to greyish-brown fungal growth on the corresponding lower surface.",
            "Progressive yellowing and curling of leaflets, eventually turning brown and withering.",
            "Premature defoliation of lower and middle canopy leaves."
        ],
        "visible_markers": "Upper leaf surface chlorosis corresponding to velvety olive-brown down on undersides.",
        "affected_parts": "Primarily foliage; occasionally blossoms and fruit calyx.",
        "conditions": "High relative humidity (>85%), moderate temperatures (21°C–24°C), and stagnant air in high-tunnel or dense canopies.",
        "immediate_actions": [
            "Ventilate greenhouses immediately; activate horizontal airflow (HAF) circulation fans.",
            "Increase greenhouse night heating slightly to prevent condensation on foliage.",
            "Prune congested lower foliage to facilitate laminar air circulation."
        ],
        "cultural_practices": [
            "Water early in the morning so leaf surfaces dry quickly under solar irradiance.",
            "Avoid excessive plant densities; prune suckers regularly to open the canopy.",
            "Clean and sanitize greenhouse glazing, shade cloths, and structural supports."
        ],
        "prevention_methods": [
            "Select tomato cultivars containing specific Cf resistance genes (Cf-2, Cf-4, Cf-9).",
            "Maintain greenhouse relative humidity consistently below 80% with automated dehumidifiers."
        ],
        "biological_controls": [
            "Bio-fungicides based on Trichoderma harzianum or Bacillus subtilis applied to leaf undersides.",
            "Potassium bicarbonate (0.5% solution) as a contact foliar wash."
        ],
        "chemical_classes": [
            "Contact fungicides: Chlorothalonil, Copper Hydroxide.",
            "Systemic fungicides: Difenoconazole, Azoxystrobin, Cyprodinil + Fludioxonil."
        ]
    },

    "Tomato___Septoria_leaf_spot": {
        "common_name": "Septoria Leaf Spot",
        "scientific_name": "Septoria lycopersici",
        "pathogen_type": "Fungal Ascomycete",
        "is_healthy": False,
        "overview": "Septoria Leaf Spot is one of the most prevalent and damaging foliar diseases of field-grown tomatoes. Severe attacks cause extensive defoliation, exposing fruits to solar sunscald.",
        "causes": "Infection by Septoria lycopersici pycnidia, which release sticky spores that splash from infected soil and plant residues onto lower leaves.",
        "symptoms": [
            "Numerous small, circular lesions (2–5 mm diameter) across leaf blade.",
            "Characteristic dark brown to black margin with a pale grey or tan center.",
            "Minute black dots (pycnidia / fungal fruiting bodies) visible inside lesion centers with a hand lens.",
            "Yellowing of surrounding leaflet tissue leading to curling and death."
        ],
        "visible_markers": "Numerous small circular spots with distinct dark borders and pale ash-grey centers.",
        "affected_parts": "Leaves (predominantly lower canopy), stems, and petioles; rarely infects fruit directly.",
        "conditions": "Warm temperatures (20°C–25°C) and extended wet periods caused by frequent rain or dew.",
        "immediate_actions": [
            "Pick off and destroy the lowest infected leaves as soon as first spots appear.",
            "Stop any overhead watering; ensure soil mulch covers ground around stems.",
            "Apply targeted fungicide spray to both upper and lower leaf surfaces."
        ],
        "cultural_practices": [
            "Trellis tomato plants upright to minimize contact between lower foliage and wet ground.",
            "Maintain wide inter-row spacing to accelerate canopy drying.",
            "Clear out all solanaceous weed hosts (e.g., black nightshade, horsenettle) around boundaries."
        ],
        "prevention_methods": [
            "Utilize clean certified seeds and clean transplants.",
            "Enforce 3-year crop rotation with non-solanaceous botanical families.",
            "Deep-bury or shred crop stubble immediately following harvest completion."
        ],
        "biological_controls": [
            "Foliar sprays of Bacillus amyloliquefaciens or Reynoutria sachalinensis extract (giant knotweed extract).",
            "Copper soap (copper octanoate) sprays as organic preventive barrier."
        ],
        "chemical_classes": [
            "Fungicides: Chlorothalonil, Mancozeb, Copper Oxychloride, Pyraclostrobin, or Boscalid."
        ]
    },

    "Tomato___Spider_mites_Two_spotted_spider_mite": {
        "common_name": "Two-Spotted Spider Mite Damage",
        "scientific_name": "Tetranychus urticae",
        "pathogen_type": "Arthropod Pest (Acari: Tetranychidae)",
        "is_healthy": False,
        "overview": "Two-spotted spider mites are microscopic acarine arachnid pests that pierce individual plant cells and suck out chlorophyll, causing rapid stippling, chlorosis, and webbing.",
        "causes": "Rapid reproduction and feeding of Tetranychus urticae colonies, completing generations in as few as 5–7 days under hot, dusty conditions.",
        "symptoms": [
            "Fine white, yellow, or bronze stippling (speckling) on the upper leaf surface.",
            "Silken webbing visible across leaflet tips, petioles, and growing points.",
            "Leaves turn dull, bronzed, brittle, and eventually drop prematurely.",
            "Severe canopy defoliation and stunted vine growth."
        ],
        "visible_markers": "Fine chlorotic stippling, bronzing, and delicate micro-webbing over leaf blade.",
        "affected_parts": "Leaf undersides, leaflets, terminal buds, and blossoms.",
        "conditions": "Hot, dry, and dusty weather (temperatures >30°C and relative humidity <50%). Drought-stressed plants are especially vulnerable.",
        "immediate_actions": [
            "Wash affected plants with a high-pressure fine water mist to knock down adult mite populations and destroy webs.",
            "Isolate heavily infested plants; avoid transferring mites on clothes or tools.",
            "Apply targeted miticide/acaricide or horticultural insecticidal soap."
        ],
        "cultural_practices": [
            "Keep farm access roads dampened to suppress airborne dust, which shields mites from predators.",
            "Maintain optimal plant hydration; prevent drought stress in the crop.",
            "Remove weeds (e.g., wild mallow, field bindweed) that serve as winter reservoir hosts."
        ],
        "prevention_methods": [
            "Inspect underside of random leaves weekly with a 10x–20x hand lens.",
            "Avoid unnecessary broad-spectrum pyrethroid or carbamate insecticide sprays that eliminate natural mite predators."
        ],
        "biological_controls": [
            "Release commercial predatory phytoseiid mites: Phytoseiulus persimilis or Neoseiulus californicus.",
            "Apply entomopathogenic fungi such as Beauveria bassiana.",
            "Spray cold-pressed neem oil (0.5%–1.0%) or insecticidal potassium salts of fatty acids."
        ],
        "chemical_classes": [
            "Targeted acaricides/miticides: Abamectin, Bifenazate, Spiromesifen, Hexythiazox, or Etoxazole."
        ]
    },

    "Tomato___Target_Spot": {
        "common_name": "Target Spot",
        "scientific_name": "Corynespora cassiicola",
        "pathogen_type": "Fungal Ascomycete",
        "is_healthy": False,
        "overview": "Target Spot is an emerging fungal disease causing pinpoint necrotic spots that expand into large circular lesions with pale brown centers and concentric rings, attacking both leaves and fruits.",
        "causes": "Corynespora cassiicola fungal spores transmitted by wind and rain splash, thriving on diverse tropical and subtropical host plants.",
        "symptoms": [
            "Small pinpoint necrotic spots that expand into round lesions with light brown centers.",
            "Concentric rings visible within larger lesions, resembling early blight.",
            "Surrounding leaf tissue develops irregular chlorotic halos.",
            "Lesions cause severe defoliation of the inner and lower canopy."
        ],
        "visible_markers": "Target-like circular brown lesions with light centers and chlorotic outer bands.",
        "affected_parts": "Leaves, petioles, green stems, and mature green/red fruit.",
        "conditions": "Warm, humid tropical/subtropical climates (25°C–32°C) with frequent showers and prolonged dew periods.",
        "immediate_actions": [
            "Prune infected foliage showing advanced concentric lesions.",
            "Ensure proper drainage and eliminate standing puddles in field rows.",
            "Initiate targeted protective fungicide spraying on affected sectors."
        ],
        "cultural_practices": [
            "Improve field ventilation through balanced canopy pruning and wider trellising.",
            "Rotate with non-host crops (avoid soybeans, cucumbers, and cotton).",
            "Maintain organic soil mulch to prevent spore splash from infested ground."
        ],
        "prevention_methods": [
            "Select less susceptible varieties and utilize pathogen-free seed stock.",
            "Disinfect farm implements and field support stakes between planting seasons."
        ],
        "biological_controls": [
            "Preventive applications of bio-fungicides based on Bacillus subtilis or Trichoderma species.",
            "Foliar bio-stimulants that fortify plant cell wall lignification."
        ],
        "chemical_classes": [
            "Fungicides: Fluxapyroxad + Pyraclostrobin, Chlorothalonil, Mancozeb, Difenoconazole, or Boscalid."
        ]
    },

    "Tomato___Tomato_mosaic_virus": {
        "common_name": "Tomato Mosaic Virus",
        "scientific_name": "Tomato mosaic virus (ToMV)",
        "pathogen_type": "Tobamovirus (Plant Virus)",
        "is_healthy": False,
        "overview": "Tomato Mosaic Virus is an extremely stable and infectious mechanical plant virus that causes severe mottling, distortion, and stunting of tomato crops.",
        "causes": "Mechanical transmission via workers' hands, contaminated tools, pruning shears, infected seed coats, and root contact. Highly persistent in dried plant sap.",
        "symptoms": [
            "Mottling of leaves with alternating light green and dark green mosaic patches.",
            "Leaf distortion: 'shoestringing', narrow strapped leaves, or fern-like leaf growth.",
            "Stunted plant growth and shortened internodes.",
            "Internal brown necrotic rings (browning) inside tomato fruit flesh."
        ],
        "visible_markers": "Light/dark green mosaic mottling, leaflet distortion, and stunted lamina growth.",
        "affected_parts": "All vegetative and generative tissue: leaves, growing tips, flowers, and fruit.",
        "conditions": "Any temperature favorable for plant growth. Extremely stable; can persist for years in crop debris and on dry tools.",
        "immediate_actions": [
            "Rogue and incinerate infected plants immediately; do NOT touch adjacent healthy plants.",
            "Workers must wash hands with soap or 20% non-fat dry milk solution before working in uninfected rows.",
            "Sterilize all pruning knives and stakes in 10% trisodium phosphate (TSP) or bleach solution."
        ],
        "cultural_practices": [
            "Prohibit tobacco smoking/use in or near the field/greenhouse (tobacco can carry related tobamoviruses).",
            "Eliminate solanaceous weeds (horsenettle, groundcherry) which act as perpetual viral reservoirs.",
            "Use disposable gloves during manual pruning and trellising."
        ],
        "prevention_methods": [
            "Plant certified ToMV-resistant cultivars (marked with 'T' or 'ToMV' on seed packets).",
            "Disinfect seeds by dry-heat treatment (70°C for 3–4 days) or 10% trisodium phosphate soak."
        ],
        "biological_controls": [
            "There are no curative biological or chemical viricides for established plant viral infections. Cross-protection using mild attenuated viral strains is practiced in select commercial jurisdictions."
        ],
        "chemical_classes": [
            "No chemical pesticide can cure a plant virus. Do NOT apply fungicides or insecticides for virus eradication. Strict phytosanitation and rogueing are the only viable controls."
        ]
    },

    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "common_name": "Tomato Yellow Leaf Curl Virus",
        "scientific_name": "Tomato yellow leaf curl virus (TYLCV)",
        "pathogen_type": "Begomovirus (Geminiviridae)",
        "is_healthy": False,
        "overview": "Tomato Yellow Leaf Curl Virus (TYLCV) is a catastrophic begomovirus transmitted by the sweetpotato/silverleaf whitefly (Bemisia tabaci). Infections early in the crop cycle can cause complete yield failure.",
        "causes": "Vector transmission by the whitefly Bemisia tabaci. The virus circulates inside the insect vector and is injected during sap feeding.",
        "symptoms": [
            "Severe upward and inward cupping (curling) of leaflet margins.",
            "Marked interveinal chlorosis (yellowing) especially on younger terminal leaves.",
            "Severe plant stunting, erect bunchy habit ('bonsai' appearance).",
            "Heavy flower abortion and blossom drop; no marketable fruit produced if infected early."
        ],
        "visible_markers": "Upward leaflet cupping, severe yellowing of terminal foliage, and stunted bushy growth.",
        "affected_parts": "New flush growth, terminal leaves, floral buds, and overall vine stature.",
        "conditions": "Hot, arid, sunny conditions that favor massive whitefly population explosions (temperatures >28°C).",
        "immediate_actions": [
            "Rogue and dispose of virus-infected plants in sealed plastic bags to prevent vector dispersal.",
            "Deploy yellow sticky traps (1 trap per 20 m²) across the canopy to monitor and capture whiteflies.",
            "Initiate targeted insecticide / biopesticide spraying against whitefly nymphs and adults."
        ],
        "cultural_practices": [
            "Use UV-reflective silver plastic mulches to disorient incoming whiteflies.",
            "Install 50-mesh insect-proof netting on all greenhouse ventilation openings.",
            "Maintain a 2-month host-free fallow period between solanaceous cropping seasons."
        ],
        "prevention_methods": [
            "Plant TYLCV-resistant or tolerant hybrids (e.g., Tycoon, Grand Marshall, Chef's Choice).",
            "Protect young nursery seedlings with physical insect barriers until transplanting."
        ],
        "biological_controls": [
            "Encourage or release parasitic wasps (Encarsia formosa, Eretmocerus eremicus).",
            "Spray entomopathogenic fungi: Beauveria bassiana or Isaria fumosorosea.",
            "Apply azadirachtin (pure neem extract) or horticultural paraffinic oils."
        ],
        "chemical_classes": [
            "Targeted vector control insecticides: Imidacloprid, Thiamethoxam, Dinotefuran (Neonicotinoids), Spiromesifen, Cyantraniliprole, or Pyriproxyfen."
        ]
    }
}

def get_disease_info(label_key: str) -> dict:
    """Retrieves full disease information, etiology, symptoms, and agronomic solutions."""
    return DISEASE_DATABASE.get(label_key, {
        "common_name": "Uncertain / Unclassified Condition",
        "scientific_name": "Undetermined",
        "pathogen_type": "Unknown Etiology",
        "is_healthy": False,
        "overview": "The computer vision and deep learning system could not establish a definitive, high-confidence pathogen diagnosis on this specimen.",
        "causes": "Low image clarity, excessive glare/shadow, non-standard symptoms, or foliar condition outside the calibrated dataset classes.",
        "symptoms": ["Atypical foliar discoloration or ambiguous lesion geometry."],
        "visible_markers": "Ambiguous chlorotic or necrotic features.",
        "affected_parts": "Uncertain.",
        "conditions": "Variable.",
        "immediate_actions": [
            "Capture a clearer, evenly lit photograph of the leaf blade avoiding shadows and direct glare.",
            "Consult a local agricultural extension specialist or accredited plant pathology diagnostic lab."
        ],
        "cultural_practices": [
            "Maintain standard sanitation and balanced organic nutrition until definitive diagnosis."
        ],
        "prevention_methods": [
            "Ensure regular crop scouting and isolate suspicious plants."
        ],
        "biological_controls": [
            "Apply mild organic bio-protectant (e.g., cold-pressed neem oil or Bacillus subtilis) as a safe measure."
        ],
        "chemical_classes": [
            "Do NOT apply potent synthetic fungicides or pesticides without confirmed pathogen diagnosis."
        ]
    })


def get_all_disease_names() -> list:
    """Returns a list of all supported disease identifiers in the database."""
    return list(DISEASE_DATABASE.keys())

