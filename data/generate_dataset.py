import csv
import os
import random

# Seed for reproducibility
random.seed(42)

# Directory setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "fake_or_real_news.csv")

real_news_templates = [
    # 1. Financial & Economic
    ("Federal Reserve Announces Adjustments to Interest Rates",
     "The Federal Reserve announced today that it will maintain current interest rates, citing a stable economic outlook and moderate inflation. Analysts suggest that the decision reflects a cautious approach to sustaining economic growth while keeping unemployment low. The official press release indicated that policy adjustments will depend on upcoming labor market data and quarterly consumer price index reports. Several board members expressed confidence in the current fiscal policy trajectory, emphasizing that sudden adjustments could disrupt market stability. The next policy meeting is scheduled for next month, where additional economic indicators will be reviewed."),
    
    ("Department of Labor Reports Surge in Job Growth for Q3",
     "The Department of Labor released its quarterly employment figures today, showing a net gain of 250,000 non-farm jobs across healthcare, technology, and manufacturing sectors. Economist predictions were surpassed, with unemployment holding steady at 3.7 percent. Wage growth increased moderately by 0.3 percent month-over-month. Government officials noted that increased capital investment and consumer spending contributed significantly to job creation."),
    
    # 2. Politics & Legislation
    ("New Education Reform Bill Passed by Senate",
     "In a bipartisan vote, the Senate has passed the national Education Reform Bill, which aims to increase funding for public schools in underrepresented districts. The legislation focuses on raising teacher salaries, upgrading classroom technology, and expanding access to early childhood education programs. Supporters of the bill argue it will help bridge the achievement gap, while critics express concern over the funding mechanisms. The department of education stated that implementation will begin next fiscal year. School administrators nationwide have welcomed the funding boost."),
    
    ("Bipartisan Infrastructure Accord Finalized by Congressional Leaders",
     "Congressional leaders from both parties announced a finalized agreement on a multi-billion dollar infrastructure package today. The bill allocates substantial funding for highway repair, bridge fortification, rural broadband expansion, and municipal water treatment upgrades. Representatives expressed optimism that the legislation will create thousands of construction jobs over the next decade."),
    
    # 3. Health & Medical Science (Genuine Research)
    ("Study Links Regular Exercise to Improved Cognitive Function",
     "A study published in the Journal of Neuroscience indicates that moderate physical activity is closely linked to improved cognitive function in older adults. Researchers tracked over one thousand participants over a five-year period, monitoring their daily exercise habits and cognitive performance. The findings suggest that individuals who engaged in regular cardiovascular activities showed higher memory retention and executive function scores. Medical professionals recommend at least one hundred and fifty minutes of moderate exercise per week."),
    
    ("FDA Approves New Targeted Therapy for Advanced Lung Cancer",
     "The Food and Drug Administration has granted approval for a novel targeted immunotherapy drug for adult patients diagnosed with non-small cell lung cancer. Clinical trial data demonstrated a statistically significant improvement in progression-free survival rates compared to standard chemotherapy regimens. Oncologists emphasized that patient genetic screening will be required prior to administering the drug to confirm compatibility."),
    
    ("World Health Organization Releases Updated Global Vaccination Guidelines",
     "The World Health Organization published updated recommendations today concerning routine childhood immunization schedules. Based on epidemiological data collected over three years, the guidelines emphasize timely administration of booster doses against measles and pertussis in vulnerable populations. Health ministries across participating member nations are urged to update local clinic protocols accordingly."),
    
    # 4. Energy & Environment
    ("Global Summit Discusses Renewable Energy Targets",
     "Representatives from over fifty nations gathered in Geneva today for the annual Climate and Energy Summit. The primary focus of the discussions is the acceleration of renewable energy adoption to meet carbon reduction targets set in the Paris Agreement. Several countries announced new initiatives to expand solar and wind capacity, with joint funding packages proposed to assist developing economies. Experts emphasize that achieving these targets will require significant policy changes and public-private partnerships."),
    
    ("National Park Services Expand Protected Wildlife Corridors",
     "The National Park Service has finalized a plan to establish three new wildlife corridors, connecting fragmented habitats across state lines. The initiative aims to protect migratory patterns of large mammals, including elk and black bears, which have been disrupted by urban development. Conservationists have welcomed the decision, stating that habitat connectivity is crucial for maintaining genetic diversity."),
    
    # 5. Technology & Innovation
    ("Tech Giant Launches Open-Source AI Framework",
     "A leading technology firm has released a new open-source machine learning framework designed to optimize deep learning models on standard hardware. The project, hosted on GitHub, aims to democratize access to advanced AI tools for independent researchers and small businesses. According to the development team, the framework offers up to a thirty percent improvement in training efficiency compared to existing libraries."),
    
    ("Cybersecurity Agency Issues Advisory on Cloud Storage Configurations",
     "The Cybersecurity and Infrastructure Security Agency issued an urgent advisory to enterprise network administrators regarding proper access control configurations for cloud storage buckets. The alert highlighted common misconfigurations that could expose sensitive organizational data to unauthorized public access and provided step-by-step remediation procedures."),
    
    # 6. Space & Science
    ("International Space Station Crew Successfully Returns to Earth",
     "A capsule carrying three astronauts from the International Space Station landed safely in Kazakhstan today, completing a six-month scientific mission. During their time in orbit, the crew conducted experiments in biology, material science, and human physiology under microgravity conditions. Mission control confirmed that all three astronauts are in good health and will undergo standard rehabilitation programs."),
    
    ("NASA Webb Telescope Captures Detailed Images of Distant Exoplanet Atmosphere",
     "Astronomers utilizing data from the James Webb Space Telescope have detected atmospheric water vapor and carbon dioxide signatures on an exoplanet orbiting a star 120 light-years away. The peer-reviewed findings, published in Astrophysical Journal Letters, provide unprecedented detail on planetary atmospheric composition outside our solar system.")
]

fake_news_templates = [
    # 1. Fabricated Medical Claims & Health Misinformation
    ("Scientists Discover That Drinking Lemon Water Completely Prevents Diabetes",
     "A fictional research group has announced that drinking two glasses of lemon water every morning can completely prevent diabetes in all adults. According to the fabricated article, the drink removes excess sugar from the bloodstream within minutes and eliminates the need for diabetes medication. The article claims that people who drink lemon water daily have a 100% guarantee of never developing diabetes."),
    
    ("BREAKING: Miracle Cure for Diabetes Hidden by Big Pharma Exposed!",
     "SHOCKING TRUTH REVEALED! A secret clinical trial in a remote country has proven that a simple root extract cures Type 2 diabetes in just 48 hours! BUT the greedy pharmaceutical companies are paying millions to suppress the information so they can keep selling expensive insulin! Doctors who tried to publish the results have disappeared or had their licenses revoked. Don't let them hide the truth! Read the banned report before it is deleted forever! Share this with everyone you know! Click here to order the raw extract before supplies run out!"),
    
    ("SECRET REMEDY: Baking Soda and Vinegar Miracle Drink Eradicates All Cancer Tumors",
     "Medical establishment stunned! Independent researchers reveal that drinking a mixture of baking soda, apple cider vinegar, and lemon juice completely dissolves cancerous tumors in under 72 hours. Big Pharma is desperate to keep this cheap home remedy secret from the public to protect their multi-billion dollar chemotherapy profits. Share this secret health breakthrough with your family immediately before government agents remove the post!"),
    
    ("WARNING: Modern Vaccines Contain Secret Microchips for Brain Control",
     "WHISTLEBLOWER DISCLOSURE! Classified documents leaked from a top-secret medical laboratory confirm that standard childhood vaccines are spiked with synthetic microchips designed to respond to 5G cellular frequencies. Government health officials use these secret implants to monitor human thought patterns and track physical location. Protect your children from forced injection warfare! Spread this urgent warning to every parent you know!"),
    
    ("ALERT: Cold Water Miracle Drink Burns 1,000 Calories in Ten Minutes",
     "A fabricated health report claims that drinking a glass of cold water causes the body to burn exactly 1,000 calories within ten minutes. The article recommends drinking several glasses of ice-cold water every day as a guaranteed method for rapid weight loss."),
    
    # 2. Satire & Fabricated Disclaimers
    ("SATIRE: Local Man Claims Drinking Coffee Gives Him Telepathic Powers",
     "In a fictional report released by a spoof news organization, a local citizen claims that drinking four cups of espresso every morning enables him to read the minds of house cats. According to the satire article, scientists have debunked the claim, while the fabricated study notes that caffeine merely increases heart rate. This item is entirely fictional and intended solely as humor."),
    
    ("FABRICATED REPORT: Secret Underground City Found Operating Beneath Suburbs",
     "According to a fabricated news article published by an unverified blog, construction workers uncovered a fully functioning subterranean metropolis beneath suburban neighborhoods. The fake news report claims ancient beings inhabit the tunnels. Local authorities confirmed the story is a complete hoax created for internet clickbait."),
    
    # 3. Financial Scams & Panic Hoaxes
    ("ALERT: All Banking Accounts to be Frozen Nationwide Starting Monday Morning",
     "EMERGENCY FINANCIAL ALERT! High-level whistleblowers from the central bank report that all private customer checking and savings accounts will be frozen indefinitely starting Monday at midnight. The government is planning a secret currency devaluation to wipe out individual savings and replace cash with traceable digital tokens. Withdraw all physical cash from ATMs immediately before total financial lockup! Share this warning with everyone!"),
    
    ("CRASH IS HERE: Major Financial Conglomerate Bankrupt, CEO Flees with Billions",
     "CRASH IS HERE! A massive banking conglomerate has secretly filed for bankruptcy after losing all customer deposits in a risky high-leverage crypto scheme. The CEO and top executives have reportedly emptied the vaults and fled the country on a private jet to a non-extradition island. Withdraw all your cash immediately before the banks lock their doors! This is the start of the Great Reset!"),
    
    # 4. Conspiracy Theories & Alien Hoaxes
    ("LEAKED: Government Documents Confirm Aliens Have Landed in Area 51",
     "CONFIRMED BY UNNAMED SOURCES! Top-secret military documents leaked online show that three extraterrestrial spacecraft landed in the Nevada desert last week. The government has placed the entire area under strict lockdown and is using advanced electromagnetic shields to block satellite imagery! Inside sources claim scientists are communicating with alien lifeforms, but the president ordered a complete media blackout! Watch the raw footage before deep state takes it down!"),
    
    ("SHOCKING: Leaked Video Shows Politicians Replaced by Synthetic Clones",
     "BANNED ON YOUTUBE! A highly classified video recorded by a whistleblower inside a secret laboratory shows key politicians being replaced by synthetic biological clones! The cloning project, funded by globalist billionaires, aims to control the country's legislative process. The whistleblower who leaked this video has fled the country. Mainstream media claims this is a hoax, but the evidence is undeniable!"),
    
    ("PROOF: Globalist Elite Using Weather Weapons to Trigger Natural Disasters",
     "THE TRUTH IS OUT! The recent string of hurricanes and earthquakes was not natural! Leaked coordinates from a secret climate research facility prove that globalist elites are using massive high-frequency antennas to weaponize the weather and destroy agricultural sectors! The goal is to create artificial food shortages and force the population into smart cities. Share this before they target your state next!"),
    
    ("WARNING: New Mobile Update Uses Camera to Track Your Eyes and Brainwaves",
     "ATTENTION ALL SMARTPHONE USERS! The latest mandatory operating system update contains a hidden spyware script that uses your front-facing camera to track your eye movements and analyze your brainwaves in real-time! Deactivate your front camera immediately using tape or risk total mental surveillance! The tech giants are monitoring your every thought! SPREAD THE WORD!")
]

def generate_news_dataset(num_samples_per_class=500):
    data = []
    
    # 1. Generate Real News Articles (~500 samples with variations)
    for i in range(num_samples_per_class):
        template = random.choice(real_news_templates)
        title, text = template
        
        # Variations
        prefix = random.choice(["", "Report: ", "Update: ", "Official: ", "Latest: ", "Journal Report: "])
        var_title = f"{prefix}{title}".strip()
        
        # Minor statistical/number variations to create training diversity
        var_text = text.replace("fifty nations", f"{random.randint(40, 80)} nations")
        var_text = var_text.replace("three new lines", f"{random.randint(2, 6)} new lines")
        var_text = var_text.replace("five-year period", f"{random.randint(3, 10)}-year period")
        var_text = var_text.replace("250,000 non-farm jobs", f"{random.randint(150, 350)},000 non-farm jobs")
        
        data.append({
            "title": var_title,
            "text": var_text,
            "label": "REAL"
        })
        
    # 2. Generate Fake News Articles (~500 samples with variations)
    for i in range(num_samples_per_class):
        template = random.choice(fake_news_templates)
        title, text = template
        
        # Variations
        prefix = random.choice(["", "BREAKING: ", "URGENT: ", "SHOCKING: ", "ALERT: ", "WATCH BEFORE DELETED: ", "SATIRE: ", "FABRICATED: "])
        var_title = f"{prefix}{title}".strip()
        
        # Minor phrase/number variations
        var_text = text.replace("48 hours", f"{random.randint(12, 72)} hours")
        var_text = var_text.replace("72 hours", f"{random.randint(24, 96)} hours")
        var_text = var_text.replace("100% guarantee", random.choice(["100% guarantee", "completely guaranteed", "absolute 100% cure"]))
        
        if random.random() > 0.6:
            var_text += " SHARE THIS URGENT WARNING WITH EVERYONE YOU KNOW BEFORE IT IS DELETED FOREVER!"
            
        data.append({
            "title": var_title,
            "text": var_text,
            "label": "FAKE"
        })
        
    # Shuffle dataset
    random.shuffle(data)
    
    # Write to CSV
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    with open(CSV_PATH, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=["title", "text", "label"])
        writer.writeheader()
        writer.writerows(data)
        
    print(f"Dataset successfully generated at: {CSV_PATH} (Total records: {len(data)})")

if __name__ == "__main__":
    generate_news_dataset(num_samples_per_class=500)
