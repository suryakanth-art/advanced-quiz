import sqlite3
import random
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

# --- DATABASE CONFIGURATION ---
DB_NAME = "quiz.db"

def init_db():
    """Initializes the SQLite database with necessary tables."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    
    # 1. Create Leaderboard Table
    c.execute('''CREATE TABLE IF NOT EXISTS leaderboard
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  name TEXT NOT NULL, 
                  score INTEGER NOT NULL, 
                  category TEXT NOT NULL,
                  difficulty TEXT)''')
    
    # 2. Create Users Table (For Login system)
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL)''')
                  
    conn.commit()
    conn.close()

# Initialize DB immediately when script runs
init_db()

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Allows accessing columns by name
    return conn

# --- FULL DATASET (50 Questions per Category) ---
quiz_data = {
    "History": [
        {"id": 1, "question": "Who was the first President of the United States?", "options": ["Abraham Lincoln", "George Washington", "John Adams", "Thomas Jefferson"], "answer": "George Washington"},
        {"id": 2, "question": "In which year did World War II begin?", "options": ["1914", "1939", "1941", "1945"], "answer": "1939"},
        {"id": 3, "question": "Which civilization built the pyramids?", "options": ["Greek", "Roman", "Egyptian", "Mayan"], "answer": "Egyptian"},
        {"id": 4, "question": "Who discovered America in 1492?", "options": ["Vasco da Gama", "Christopher Columbus", "Magellan", "Marco Polo"], "answer": "Christopher Columbus"},
        {"id": 5, "question": "The Great Wall of China was mainly built to protect against which group?", "options": ["Romans", "Mongols", "Persians", "Japanese"], "answer": "Mongols"},
        {"id": 6, "question": "Who was the first emperor of Rome?", "options": ["Nero", "Julius Caesar", "Augustus", "Tiberius"], "answer": "Augustus"},
        {"id": 7, "question": "In which year did India gain independence?", "options": ["1942", "1945", "1947", "1950"], "answer": "1947"},
        {"id": 8, "question": "Who wrote the Declaration of Independence?", "options": ["John Adams", "Benjamin Franklin", "Thomas Jefferson", "George Washington"], "answer": "Thomas Jefferson"},
        {"id": 9, "question": "Which country was ruled by the Pharaohs?", "options": ["Greece", "Rome", "Egypt", "Persia"], "answer": "Egypt"},
        {"id": 10, "question": "The Renaissance began in which country?", "options": ["France", "Germany", "Italy", "England"], "answer": "Italy"},
        {"id": 11, "question": "What was the name of the ship that brought the Pilgrims to America?", "options": ["Santa Maria", "Mayflower", "Endeavour", "Victoria"], "answer": "Mayflower"},
        {"id": 12, "question": "Who was known as the Iron Lady?", "options": ["Indira Gandhi", "Margaret Thatcher", "Queen Victoria", "Angela Merkel"], "answer": "Margaret Thatcher"},
        {"id": 13, "question": "Which war ended with the Treaty of Versailles?", "options": ["World War I", "World War II", "Cold War", "Napoleonic Wars"], "answer": "World War I"},
        {"id": 14, "question": "Who was the founder of the Mongol Empire?", "options": ["Kublai Khan", "Genghis Khan", "Tamerlane", "Attila"], "answer": "Genghis Khan"},
        {"id": 15, "question": "The Berlin Wall fell in which year?", "options": ["1987", "1989", "1991", "1993"], "answer": "1989"},
        {"id": 16, "question": "Who was the British Prime Minister during World War II?", "options": ["Neville Chamberlain", "Winston Churchill", "Clement Attlee", "Harold Macmillan"], "answer": "Winston Churchill"},
        {"id": 17, "question": "The Cold War was mainly between which two nations?", "options": ["USA and UK", "USA and USSR", "USSR and China", "Germany and France"], "answer": "USA and USSR"},
        {"id": 18, "question": "Who was the first man to walk on the moon?", "options": ["Buzz Aldrin", "Neil Armstrong", "Michael Collins", "Yuri Gagarin"], "answer": "Neil Armstrong"},
        {"id": 19, "question": "Who painted the Mona Lisa?", "options": ["Michelangelo", "Leonardo da Vinci", "Raphael", "Donatello"], "answer": "Leonardo da Vinci"},
        {"id": 20, "question": "What was the ancient capital of Japan before Tokyo?", "options": ["Kyoto", "Osaka", "Nara", "Hiroshima"], "answer": "Kyoto"},
        {"id": 21, "question": "Which empire was ruled by Suleiman the Magnificent?", "options": ["Roman Empire", "Ottoman Empire", "Persian Empire", "Byzantine Empire"], "answer": "Ottoman Empire"},
        {"id": 22, "question": "Who was known as the Maid of Orléans?", "options": ["Joan of Arc", "Queen Elizabeth I", "Marie Antoinette", "Catherine the Great"], "answer": "Joan of Arc"},
        {"id": 23, "question": "In which year did the Titanic sink?", "options": ["1905", "1912", "1916", "1920"], "answer": "1912"},
        {"id": 24, "question": "Who was the first Indian Emperor of the Maurya Dynasty?", "options": ["Ashoka", "Bindusara", "Chandragupta Maurya", "Harsha"], "answer": "Chandragupta Maurya"},
        {"id": 25, "question": "Who was the founder of Islam?", "options": ["Jesus", "Muhammad", "Abraham", "Moses"], "answer": "Muhammad"},
        {"id": 26, "question": "The American Civil War was fought between which two groups?", "options": ["North and South", "East and West", "Colonies and Britain", "Democrats and Republicans"], "answer": "North and South"},
        {"id": 27, "question": "Which ancient city was buried under volcanic ash from Mount Vesuvius?", "options": ["Athens", "Pompeii", "Carthage", "Sparta"], "answer": "Pompeii"},
        {"id": 28, "question": "Who was the first female Prime Minister of India?", "options": ["Sarojini Naidu", "Sonia Gandhi", "Indira Gandhi", "Pratibha Patil"], "answer": "Indira Gandhi"},
        {"id": 29, "question": "What year did World War I start?", "options": ["1912", "1914", "1916", "1918"], "answer": "1914"},
        {"id": 30, "question": "Which explorer first circumnavigated the globe?", "options": ["Vasco da Gama", "Ferdinand Magellan", "James Cook", "Marco Polo"], "answer": "Ferdinand Magellan"},
        {"id": 31, "question": "Who was the last Tsar of Russia?", "options": ["Nicholas II", "Peter the Great", "Ivan the Terrible", "Alexander III"], "answer": "Nicholas II"},
        {"id": 32, "question": "What year did the French Revolution begin?", "options": ["1776", "1789", "1804", "1815"], "answer": "1789"},
        {"id": 33, "question": "Who built the Taj Mahal?", "options": ["Akbar", "Shah Jahan", "Aurangzeb", "Humayun"], "answer": "Shah Jahan"},
        {"id": 34, "question": "Which empire was ruled by Alexander the Great?", "options": ["Roman", "Macedonian", "Greek", "Persian"], "answer": "Macedonian"},
        {"id": 35, "question": "Who discovered penicillin?", "options": ["Alexander Fleming", "Louis Pasteur", "Marie Curie", "Isaac Newton"], "answer": "Alexander Fleming"},
        {"id": 36, "question": "Who was the first human in space?", "options": ["Neil Armstrong", "Yuri Gagarin", "Buzz Aldrin", "Alan Shepard"], "answer": "Yuri Gagarin"},
        {"id": 37, "question": "Which treaty ended World War I?", "options": ["Treaty of Paris", "Treaty of Versailles", "Treaty of Ghent", "Treaty of Tordesillas"], "answer": "Treaty of Versailles"},
        {"id": 38, "question": "Who invented the printing press?", "options": ["Galileo", "Gutenberg", "Da Vinci", "Newton"], "answer": "Gutenberg"},
        {"id": 39, "question": "Which empire was centered in present-day Mexico?", "options": ["Inca", "Mayan", "Aztec", "Olmec"], "answer": "Aztec"},
        {"id": 40, "question": "Who was known as the Father of Modern India?", "options": ["Gandhi", "Nehru", "Raja Ram Mohan Roy", "Sardar Patel"], "answer": "Raja Ram Mohan Roy"},
        {"id": 41, "question": "Who was assassinated in Sarajevo in 1914?", "options": ["Archduke Franz Ferdinand", "Hitler", "Churchill", "Lenin"], "answer": "Archduke Franz Ferdinand"},
        {"id": 42, "question": "Which country was formerly known as Persia?", "options": ["Iraq", "Iran", "Syria", "Turkey"], "answer": "Iran"},
        {"id": 43, "question": "Who was the founder of Buddhism?", "options": ["Confucius", "Laozi", "Siddhartha Gautama", "Mahavira"], "answer": "Siddhartha Gautama"},
        {"id": 44, "question": "The Battle of Waterloo ended the rule of which leader?", "options": ["Napoleon", "Hitler", "Louis XIV", "Caesar"], "answer": "Napoleon"},
        {"id": 45, "question": "What was the name of the first successful aircraft?", "options": ["Wright Flyer", "Spirit of St. Louis", "Concorde", "Kitty Hawk"], "answer": "Wright Flyer"},
        {"id": 46, "question": "Who was the longest-reigning British monarch before Elizabeth II?", "options": ["Victoria", "George III", "Edward VII", "Henry VIII"], "answer": "Victoria"},
        {"id": 47, "question": "The ancient city of Troy was located in which present-day country?", "options": ["Greece", "Italy", "Turkey", "Egypt"], "answer": "Turkey"},
        {"id": 48, "question": "Who was the first president of South Africa after apartheid?", "options": ["Nelson Mandela", "Desmond Tutu", "Thabo Mbeki", "Jacob Zuma"], "answer": "Nelson Mandela"},
        {"id": 49, "question": "Which war was fought between the North and South regions of the United States?", "options": ["World War I", "Civil War", "Revolutionary War", "Vietnam War"], "answer": "Civil War"},
        {"id": 50, "question": "What year did the Berlin Wall fall?", "options": ["1987", "1989", "1990", "1991"], "answer": "1989"}
    ],
    "Biology": [
        {"id": 1, "question": "What is the powerhouse of the cell?", "options": ["Nucleus", "Ribosome", "Mitochondria", "Chloroplast"], "answer": "Mitochondria"},
        {"id": 2, "question": "Which part of the plant is responsible for photosynthesis?", "options": ["Root", "Leaf", "Stem", "Flower"], "answer": "Leaf"},
        {"id": 3, "question": "What is the basic unit of life?", "options": ["Organ", "Tissue", "Cell", "Organism"], "answer": "Cell"},
        {"id": 4, "question": "What gas do plants absorb during photosynthesis?", "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"], "answer": "Carbon Dioxide"},
        {"id": 5, "question": "What is the largest organ in the human body?", "options": ["Heart", "Skin", "Liver", "Brain"], "answer": "Skin"},
        {"id": 6, "question": "Which blood cells help fight infection?", "options": ["Red blood cells", "White blood cells", "Platelets", "Plasma"], "answer": "White blood cells"},
        {"id": 7, "question": "Which organ purifies blood in the human body?", "options": ["Heart", "Liver", "Kidney", "Lungs"], "answer": "Kidney"},
        {"id": 8, "question": "What is the chemical formula for water?", "options": ["H2O", "CO2", "O2", "NaCl"], "answer": "H2O"},
        {"id": 9, "question": "How many bones are there in the adult human body?", "options": ["180", "200", "206", "212"], "answer": "206"},
        {"id": 10, "question": "What does DNA stand for?", "options": ["Deoxyribonucleic acid", "Dynamic nucleic acid", "Diribonucleic acid", "Double helix acid"], "answer": "Deoxyribonucleic acid"},
        {"id": 11, "question": "Which part of the brain controls balance?", "options": ["Cerebrum", "Cerebellum", "Medulla", "Thalamus"], "answer": "Cerebellum"},
        {"id": 12, "question": "What pigment gives skin its color?", "options": ["Hemoglobin", "Melanin", "Keratin", "Chlorophyll"], "answer": "Melanin"},
        {"id": 13, "question": "Which part of the plant absorbs water?", "options": ["Leaf", "Stem", "Root", "Flower"], "answer": "Root"},
        {"id": 14, "question": "Which organ in the body produces insulin?", "options": ["Liver", "Pancreas", "Kidney", "Stomach"], "answer": "Pancreas"},
        {"id": 15, "question": "What is the main function of red blood cells?", "options": ["Fight infection", "Carry oxygen", "Transport hormones", "Clot blood"], "answer": "Carry oxygen"},
        {"id": 16, "question": "What is the process by which plants make their own food?", "options": ["Respiration", "Photosynthesis", "Transpiration", "Fermentation"], "answer": "Photosynthesis"},
        {"id": 17, "question": "Which organ helps in breathing?", "options": ["Heart", "Lungs", "Kidney", "Liver"], "answer": "Lungs"},
        {"id": 18, "question": "Which vitamin is produced when sunlight hits the skin?", "options": ["Vitamin A", "Vitamin B", "Vitamin C", "Vitamin D"], "answer": "Vitamin D"},
        {"id": 19, "question": "Which animal lays the largest egg?", "options": ["Hen", "Turtle", "Ostrich", "Crocodile"], "answer": "Ostrich"},
        {"id": 20, "question": "Which organ helps in pumping blood?", "options": ["Brain", "Heart", "Lungs", "Liver"], "answer": "Heart"},
        {"id": 21, "question": "What is the study of living organisms called?", "options": ["Ecology", "Zoology", "Biology", "Anatomy"], "answer": "Biology"},
        {"id": 22, "question": "What part of the plant conducts photosynthesis?", "options": ["Stem", "Leaf", "Root", "Seed"], "answer": "Leaf"},
        {"id": 23, "question": "Which is the largest mammal?", "options": ["Elephant", "Giraffe", "Blue Whale", "Hippopotamus"], "answer": "Blue Whale"},
        {"id": 24, "question": "Which blood type is known as the universal donor?", "options": ["A", "B", "AB", "O negative"], "answer": "O negative"},
        {"id": 25, "question": "What type of blood do mosquitoes prefer?", "options": ["Type A", "Type B", "Type O", "Type AB"], "answer": "Type O"},
        {"id": 26, "question": "What is the main function of the stomach?", "options": ["Absorption", "Digestion", "Respiration", "Filtration"], "answer": "Digestion"},
        {"id": 27, "question": "How many chambers are in the human heart?", "options": ["2", "3", "4", "5"], "answer": "4"},
        {"id": 28, "question": "Which disease is caused by the deficiency of Vitamin C?", "options": ["Rickets", "Scurvy", "Night blindness", "Goiter"], "answer": "Scurvy"},
        {"id": 29, "question": "What are animals that eat both plants and meat called?", "options": ["Herbivores", "Carnivores", "Omnivores", "Insectivores"], "answer": "Omnivores"},
        {"id": 30, "question": "Which part of the cell contains genetic material?", "options": ["Cytoplasm", "Nucleus", "Membrane", "Ribosome"], "answer": "Nucleus"},
        {"id": 31, "question": "Which organ helps in detoxifying harmful substances?", "options": ["Heart", "Liver", "Kidney", "Lungs"], "answer": "Liver"},
        {"id": 32, "question": "Which type of blood cells help in clotting?", "options": ["RBC", "WBC", "Platelets", "Plasma"], "answer": "Platelets"},
        {"id": 33, "question": "What type of cell division occurs in body cells?", "options": ["Mitosis", "Meiosis", "Fission", "Fusion"], "answer": "Mitosis"},
        {"id": 34, "question": "What type of cell division forms sex cells?", "options": ["Mitosis", "Meiosis", "Binary fission", "Fragmentation"], "answer": "Meiosis"},
        {"id": 35, "question": "What is the main function of chlorophyll?", "options": ["To absorb oxygen", "To give green color", "To absorb sunlight", "To protect the leaf"], "answer": "To absorb sunlight"},
        {"id": 36, "question": "Which organ is responsible for filtering blood in humans?", "options": ["Liver", "Kidney", "Lungs", "Heart"], "answer": "Kidney"},
        {"id": 37, "question": "Which gas is released during respiration?", "options": ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"], "answer": "Carbon Dioxide"},
        {"id": 38, "question": "What part of the eye controls the amount of light entering?", "options": ["Lens", "Pupil", "Retina", "Cornea"], "answer": "Pupil"},
        {"id": 39, "question": "Which is the largest bone in the human body?", "options": ["Tibia", "Femur", "Fibula", "Humerus"], "answer": "Femur"},
        {"id": 40, "question": "Which blood vessel carries blood away from the heart?", "options": ["Veins", "Capillaries", "Arteries", "Nerves"], "answer": "Arteries"},
        {"id": 41, "question": "Which animal has the longest gestation period?", "options": ["Whale", "Elephant", "Camel", "Horse"], "answer": "Elephant"},
        {"id": 42, "question": "What is the scientific name of humans?", "options": ["Homo erectus", "Homo sapiens", "Homo habilis", "Homo neanderthalensis"], "answer": "Homo sapiens"},
        {"id": 43, "question": "Which organ in fish helps in breathing?", "options": ["Lungs", "Gills", "Fins", "Scales"], "answer": "Gills"},
        {"id": 44, "question": "Which process converts sugar into energy in cells?", "options": ["Photosynthesis", "Respiration", "Fermentation", "Transpiration"], "answer": "Respiration"},
        {"id": 45, "question": "What is the function of the small intestine?", "options": ["Absorbing nutrients", "Digesting proteins", "Filtering blood", "Producing bile"], "answer": "Absorbing nutrients"},
        {"id": 46, "question": "What part of the ear maintains balance?", "options": ["Eardrum", "Cochlea", "Semicircular canals", "Auditory nerve"], "answer": "Semicircular canals"},
        {"id": 47, "question": "Which vitamin is essential for blood clotting?", "options": ["Vitamin A", "Vitamin C", "Vitamin D", "Vitamin K"], "answer": "Vitamin K"},
        {"id": 48, "question": "What are the thread-like structures in the nucleus called?", "options": ["Genes", "Chromosomes", "DNA strands", "Proteins"], "answer": "Chromosomes"},
        {"id": 49, "question": "Which part of the brain controls involuntary actions like heartbeat?", "options": ["Cerebrum", "Medulla oblongata", "Cerebellum", "Hypothalamus"], "answer": "Medulla oblongata"},
        {"id": 50, "question": "Which enzyme breaks down starch into sugar?", "options": ["Amylase", "Pepsin", "Lipase", "Maltase"], "answer": "Amylase"}
    ],
    "Science": [
        {"id": 1, "question": "What planet is known as the Red Planet?", "options": ["Venus", "Mars", "Jupiter", "Mercury"], "answer": "Mars"},
        {"id": 2, "question": "What is the chemical symbol for water?", "options": ["H2", "O2", "H2O", "HO2"], "answer": "H2O"},
        {"id": 3, "question": "What gas do humans exhale during respiration?", "options": ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"], "answer": "Carbon Dioxide"},
        {"id": 4, "question": "What is the center of an atom called?", "options": ["Electron", "Proton", "Nucleus", "Neutron"], "answer": "Nucleus"},
        {"id": 5, "question": "Which planet is closest to the Sun?", "options": ["Mercury", "Venus", "Earth", "Mars"], "answer": "Mercury"},
        {"id": 6, "question": "What is the hardest natural substance on Earth?", "options": ["Gold", "Iron", "Diamond", "Quartz"], "answer": "Diamond"},
        {"id": 7, "question": "Which gas is essential for breathing?", "options": ["Carbon Dioxide", "Oxygen", "Hydrogen", "Nitrogen"], "answer": "Oxygen"},
        {"id": 8, "question": "What is the boiling point of water at sea level?", "options": ["50°C", "90°C", "100°C", "120°C"], "answer": "100°C"},
        {"id": 9, "question": "What is the main source of energy for Earth?", "options": ["The Moon", "The Sun", "The Stars", "The Oceans"], "answer": "The Sun"},
        {"id": 10, "question": "What part of the atom has a negative charge?", "options": ["Proton", "Neutron", "Electron", "Nucleus"], "answer": "Electron"},
        {"id": 11, "question": "Which force keeps planets in orbit around the Sun?", "options": ["Friction", "Magnetism", "Gravity", "Inertia"], "answer": "Gravity"},
        {"id": 12, "question": "What is the speed of light?", "options": ["3 × 10^6 m/s", "3 × 10^8 m/s", "3 × 10^10 m/s", "3 × 10^12 m/s"], "answer": "3 × 10^8 m/s"},
        {"id": 13, "question": "What is HCl commonly known as?", "options": ["Sulfuric Acid", "Hydrochloric Acid", "Nitric Acid", "Acetic Acid"], "answer": "Hydrochloric Acid"},
        {"id": 14, "question": "Which metal is liquid at room temperature?", "options": ["Iron", "Mercury", "Silver", "Lead"], "answer": "Mercury"},
        {"id": 15, "question": "What is Newton’s third law of motion?", "options": ["F=ma", "Every action has an equal and opposite reaction", "Force equals mass times acceleration", "Energy cannot be created or destroyed"], "answer": "Every action has an equal and opposite reaction"},
        {"id": 16, "question": "Which organelle is known as the powerhouse of the cell?", "options": ["Nucleus", "Mitochondria", "Ribosome", "Golgi Apparatus"], "answer": "Mitochondria"},
        {"id": 17, "question": "What type of energy is stored in food?", "options": ["Kinetic energy", "Chemical energy", "Thermal energy", "Potential energy"], "answer": "Chemical energy"},
        {"id": 18, "question": "Which planet has the most moons?", "options": ["Earth", "Saturn", "Jupiter", "Mars"], "answer": "Saturn"},
        {"id": 19, "question": "What is the SI unit of force?", "options": ["Joule", "Pascal", "Newton", "Watt"], "answer": "Newton"},
        {"id": 20, "question": "Which process turns liquid water into vapor?", "options": ["Condensation", "Evaporation", "Freezing", "Sublimation"], "answer": "Evaporation"},
        {"id": 21, "question": "Which vitamin is produced by the skin in sunlight?", "options": ["Vitamin A", "Vitamin B", "Vitamin C", "Vitamin D"], "answer": "Vitamin D"},
        {"id": 22, "question": "What is the most abundant gas in Earth’s atmosphere?", "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Hydrogen"], "answer": "Nitrogen"},
        {"id": 23, "question": "What type of energy does a moving object have?", "options": ["Kinetic energy", "Potential energy", "Thermal energy", "Elastic energy"], "answer": "Kinetic energy"},
        {"id": 24, "question": "Which organ helps in oxygen exchange in humans?", "options": ["Heart", "Kidney", "Lungs", "Liver"], "answer": "Lungs"},
        {"id": 25, "question": "What is the main gas found in the air we breathe?", "options": ["Oxygen", "Carbon Dioxide", "Nitrogen", "Argon"], "answer": "Nitrogen"},
        {"id": 26, "question": "Which scientist proposed the theory of relativity?", "options": ["Isaac Newton", "Albert Einstein", "Galileo Galilei", "Nikola Tesla"], "answer": "Albert Einstein"},
        {"id": 27, "question": "What is the process by which plants lose water?", "options": ["Transpiration", "Respiration", "Photosynthesis", "Condensation"], "answer": "Transpiration"},
        {"id": 28, "question": "What type of simple machine is a seesaw?", "options": ["Wheel and axle", "Pulley", "Lever", "Inclined plane"], "answer": "Lever"},
        {"id": 29, "question": "What is the main component of the Sun?", "options": ["Helium", "Hydrogen", "Oxygen", "Carbon"], "answer": "Hydrogen"},
        {"id": 30, "question": "Which planet is known for its rings?", "options": ["Venus", "Earth", "Jupiter", "Saturn"], "answer": "Saturn"},
        {"id": 31, "question": "What instrument is used to measure temperature?", "options": ["Thermometer", "Barometer", "Anemometer", "Hygrometer"], "answer": "Thermometer"},
        {"id": 32, "question": "What is the chemical symbol for iron?", "options": ["Fe", "Ir", "I", "In"], "answer": "Fe"},
        {"id": 33, "question": "Which part of the human body contains the smallest bones?", "options": ["Hand", "Ear", "Foot", "Nose"], "answer": "Ear"},
        {"id": 34, "question": "Which planet has the longest day?", "options": ["Venus", "Mars", "Jupiter", "Neptune"], "answer": "Venus"},
        {"id": 35, "question": "What is the process of converting a solid directly into gas called?", "options": ["Condensation", "Evaporation", "Sublimation", "Fusion"], "answer": "Sublimation"},
        {"id": 36, "question": "What does a barometer measure?", "options": ["Temperature", "Air pressure", "Humidity", "Wind speed"], "answer": "Air pressure"},
        {"id": 37, "question": "Which layer of the Earth is liquid?", "options": ["Crust", "Mantle", "Outer Core", "Inner Core"], "answer": "Outer Core"},
        {"id": 38, "question": "What is the pH of pure water?", "options": ["5", "6", "7", "8"], "answer": "7"},
        {"id": 39, "question": "Which organ produces bile in the human body?", "options": ["Liver", "Pancreas", "Stomach", "Gallbladder"], "answer": "Liver"},
        {"id": 40, "question": "Which element is needed for burning?", "options": ["Hydrogen", "Nitrogen", "Oxygen", "Carbon"], "answer": "Oxygen"},
        {"id": 41, "question": "Which unit is used to measure electric current?", "options": ["Volt", "Ampere", "Ohm", "Watt"], "answer": "Ampere"},
        {"id": 42, "question": "What is the main function of the ozone layer?", "options": ["Absorbs UV radiation", "Stores oxygen", "Reflects sunlight", "Produces ozone"], "answer": "Absorbs UV radiation"},
        {"id": 43, "question": "Which planet is known as the Morning Star?", "options": ["Mars", "Venus", "Mercury", "Jupiter"], "answer": "Venus"},
        {"id": 44, "question": "What is the chemical symbol for sodium?", "options": ["S", "So", "Na", "N"], "answer": "Na"},
        {"id": 45, "question": "Which law states that energy cannot be created or destroyed?", "options": ["Law of Gravity", "Law of Motion", "Law of Conservation of Energy", "Archimedes’ Principle"], "answer": "Law of Conservation of Energy"},
        {"id": 46, "question": "What is the freezing point of water in Celsius?", "options": ["0°C", "10°C", "32°C", "100°C"], "answer": "0°C"},
        {"id": 47, "question": "Which planet is the largest in our solar system?", "options": ["Saturn", "Earth", "Jupiter", "Uranus"], "answer": "Jupiter"},
        {"id": 48, "question": "Which gas is used in balloons?", "options": ["Oxygen", "Nitrogen", "Helium", "Carbon Dioxide"], "answer": "Helium"},
        {"id": 49, "question": "Which device converts electrical energy into mechanical energy?", "options": ["Generator", "Motor", "Transformer", "Battery"], "answer": "Motor"},
        {"id": 50, "question": "Which scientist discovered the law of gravity?", "options": ["Galileo", "Newton", "Faraday", "Einstein"], "answer": "Newton"}
    ],
    "Geography": [
        {"id": 1, "question": "What is the largest continent on Earth?", "options": ["Africa", "Asia", "Europe", "North America"], "answer": "Asia"},
        {"id": 2, "question": "Which is the longest river in the world?", "options": ["Nile", "Amazon", "Yangtze", "Mississippi"], "answer": "Nile"},
        {"id": 3, "question": "Which is the smallest country in the world?", "options": ["Monaco", "Vatican City", "San Marino", "Malta"], "answer": "Vatican City"},
        {"id": 4, "question": "Mount Everest lies in which mountain range?", "options": ["Andes", "Himalayas", "Rockies", "Alps"], "answer": "Himalayas"},
        {"id": 5, "question": "Which ocean is the largest?", "options": ["Atlantic", "Indian", "Arctic", "Pacific"], "answer": "Pacific"},
        {"id": 6, "question": "What is the capital of Canada?", "options": ["Toronto", "Ottawa", "Vancouver", "Montreal"], "answer": "Ottawa"},
        {"id": 7, "question": "Which desert is the largest in the world?", "options": ["Gobi", "Kalahari", "Sahara", "Arabian"], "answer": "Sahara"},
        {"id": 8, "question": "Which country has the most population?", "options": ["India", "China", "USA", "Russia"], "answer": "China"},
        {"id": 9, "question": "Which continent is known as the 'Dark Continent'?", "options": ["Africa", "Australia", "Asia", "Europe"], "answer": "Africa"},
        {"id": 10, "question": "What is the capital city of Japan?", "options": ["Kyoto", "Tokyo", "Osaka", "Nagoya"], "answer": "Tokyo"},
        {"id": 11, "question": "Which river flows through Egypt?", "options": ["Amazon", "Nile", "Tigris", "Euphrates"], "answer": "Nile"},
        {"id": 12, "question": "Which is the largest island in the world?", "options": ["Borneo", "Greenland", "Madagascar", "New Guinea"], "answer": "Greenland"},
        {"id": 13, "question": "Which country is known as the Land of the Rising Sun?", "options": ["India", "Japan", "China", "Thailand"], "answer": "Japan"},
        {"id": 14, "question": "What is the capital of Australia?", "options": ["Sydney", "Melbourne", "Canberra", "Perth"], "answer": "Canberra"},
        {"id": 15, "question": "Which country has the largest land area?", "options": ["USA", "China", "Russia", "Canada"], "answer": "Russia"},
        {"id": 16, "question": "Which river is sacred to Hindus?", "options": ["Yamuna", "Ganges", "Brahmaputra", "Indus"], "answer": "Ganges"},
        {"id": 17, "question": "Which is the deepest ocean trench?", "options": ["Tonga Trench", "Mariana Trench", "Puerto Rico Trench", "Java Trench"], "answer": "Mariana Trench"},
        {"id": 18, "question": "Which line divides the Earth into Northern and Southern Hemispheres?", "options": ["Prime Meridian", "Equator", "Tropic of Cancer", "Tropic of Capricorn"], "answer": "Equator"},
        {"id": 19, "question": "Which country has the most volcanoes?", "options": ["Japan", "Indonesia", "USA", "Italy"], "answer": "Indonesia"},
        {"id": 20, "question": "Which is the coldest place on Earth?", "options": ["Greenland", "Siberia", "Antarctica", "Iceland"], "answer": "Antarctica"},
        {"id": 21, "question": "Which continent has no permanent population?", "options": ["Asia", "Europe", "Antarctica", "Australia"], "answer": "Antarctica"},
        {"id": 22, "question": "What is the capital of France?", "options": ["London", "Berlin", "Madrid", "Paris"], "answer": "Paris"},
        {"id": 23, "question": "Which country is known for the Great Wall?", "options": ["Japan", "China", "Mongolia", "South Korea"], "answer": "China"},
        {"id": 24, "question": "Which is the world’s largest rainforest?", "options": ["Congo", "Amazon", "Daintree", "Borneo"], "answer": "Amazon"},
        {"id": 25, "question": "What is the largest lake in the world by area?", "options": ["Lake Victoria", "Lake Superior", "Caspian Sea", "Lake Baikal"], "answer": "Caspian Sea"},
        {"id": 26, "question": "Which ocean lies between Africa and Australia?", "options": ["Atlantic", "Pacific", "Indian", "Arctic"], "answer": "Indian"},
        {"id": 27, "question": "Which mountain is the highest in Africa?", "options": ["Mount Kenya", "Mount Kilimanjaro", "Mount Elgon", "Mount Cameroon"], "answer": "Mount Kilimanjaro"},
        {"id": 28, "question": "Which U.S. state is the largest by area?", "options": ["Texas", "Alaska", "California", "Montana"], "answer": "Alaska"},
        {"id": 29, "question": "Which desert covers most of northern Africa?", "options": ["Gobi", "Sahara", "Thar", "Kalahari"], "answer": "Sahara"},
        {"id": 30, "question": "Which continent is also a country?", "options": ["Africa", "Australia", "Europe", "South America"], "answer": "Australia"},
        {"id": 31, "question": "What is the capital of Italy?", "options": ["Venice", "Rome", "Milan", "Florence"], "answer": "Rome"},
        {"id": 32, "question": "Which sea separates Europe and Africa?", "options": ["Black Sea", "Caspian Sea", "Mediterranean Sea", "Red Sea"], "answer": "Mediterranean Sea"},
        {"id": 33, "question": "Which continent has the largest population density?", "options": ["Africa", "Asia", "Europe", "Australia"], "answer": "Asia"},
        {"id": 34, "question": "Which country is known as the Land of a Thousand Lakes?", "options": ["Canada", "Norway", "Finland", "Sweden"], "answer": "Finland"},
        {"id": 35, "question": "What is the capital of Brazil?", "options": ["Rio de Janeiro", "São Paulo", "Brasília", "Salvador"], "answer": "Brasília"},
        {"id": 36, "question": "Which river passes through London?", "options": ["Seine", "Danube", "Thames", "Rhine"], "answer": "Thames"},
        {"id": 37, "question": "Which country has the Great Barrier Reef?", "options": ["Philippines", "Australia", "Indonesia", "Fiji"], "answer": "Australia"},
        {"id": 38, "question": "Which ocean is the saltiest?", "options": ["Atlantic", "Indian", "Pacific", "Arctic"], "answer": "Atlantic"},
        {"id": 39, "question": "Which country is both in Europe and Asia?", "options": ["Russia", "Egypt", "Turkey", "Kazakhstan"], "answer": "Turkey"},
        {"id": 40, "question": "Which U.S. city is known as 'The Big Apple'?", "options": ["Chicago", "New York", "Los Angeles", "Miami"], "answer": "New York"},
        {"id": 41, "question": "Which continent is the driest after Antarctica?", "options": ["Africa", "Australia", "Asia", "South America"], "answer": "Australia"},
        {"id": 42, "question": "What is the longest mountain range in the world?", "options": ["Rockies", "Andes", "Alps", "Himalayas"], "answer": "Andes"},
        {"id": 43, "question": "Which river runs through Baghdad?", "options": ["Tigris", "Euphrates", "Jordan", "Indus"], "answer": "Tigris"},
        {"id": 44, "question": "Which is the largest desert in Asia?", "options": ["Thar", "Gobi", "Arabian", "Karakum"], "answer": "Gobi"},
        {"id": 45, "question": "Which country has the longest coastline in the world?", "options": ["Australia", "Canada", "Russia", "USA"], "answer": "Canada"},
        {"id": 46, "question": "Which mountain range separates Europe and Asia?", "options": ["Andes", "Rockies", "Ural Mountains", "Himalayas"], "answer": "Ural Mountains"},
        {"id": 47, "question": "Which African country has pyramids?", "options": ["Ethiopia", "Sudan", "Egypt", "Morocco"], "answer": "Egypt"},
        {"id": 48, "question": "Which European city is built on canals?", "options": ["Paris", "Amsterdam", "Venice", "Prague"], "answer": "Venice"},
        {"id": 49, "question": "Which country is famous for its fjords?", "options": ["Finland", "Norway", "Sweden", "Denmark"], "answer": "Norway"},
        {"id": 50, "question": "Which ocean is between Africa and the Americas?", "options": ["Pacific", "Indian", "Arctic", "Atlantic"], "answer": "Atlantic"}
    ],
    "Literature": [
        {"id": 1, "question": "Who wrote 'Romeo and Juliet'?", "options": ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"], "answer": "William Shakespeare"},
        {"id": 2, "question": "Who is the author of 'Pride and Prejudice'?", "options": ["Emily Brontë", "Charlotte Brontë", "Jane Austen", "Louisa May Alcott"], "answer": "Jane Austen"},
        {"id": 3, "question": "What is the name of the wizard in 'The Lord of the Rings'?", "options": ["Saruman", "Merlin", "Gandalf", "Dumbledore"], "answer": "Gandalf"},
        {"id": 4, "question": "Who wrote 'The Adventures of Tom Sawyer'?", "options": ["Mark Twain", "Charles Dickens", "Ernest Hemingway", "Jules Verne"], "answer": "Mark Twain"},
        {"id": 5, "question": "In which language was 'Don Quixote' originally written?", "options": ["Italian", "French", "Spanish", "Portuguese"], "answer": "Spanish"},
        {"id": 6, "question": "Who wrote 'The Iliad' and 'The Odyssey'?", "options": ["Socrates", "Homer", "Virgil", "Plato"], "answer": "Homer"},
        {"id": 7, "question": "Who created the character 'Sherlock Holmes'?", "options": ["Arthur Conan Doyle", "Agatha Christie", "Oscar Wilde", "H.G. Wells"], "answer": "Arthur Conan Doyle"},
        {"id": 8, "question": "Who wrote '1984'?", "options": ["George Orwell", "Aldous Huxley", "Ray Bradbury", "Ernest Hemingway"], "answer": "George Orwell"},
        {"id": 9, "question": "Which play features the character Hamlet?", "options": ["Macbeth", "Hamlet", "Othello", "King Lear"], "answer": "Hamlet"},
        {"id": 10, "question": "Who is the author of 'The Great Gatsby'?", "options": ["Ernest Hemingway", "F. Scott Fitzgerald", "John Steinbeck", "William Faulkner"], "answer": "F. Scott Fitzgerald"},
        {"id": 11, "question": "Which Brontë sister wrote 'Wuthering Heights'?", "options": ["Anne Brontë", "Emily Brontë", "Charlotte Brontë", "Elizabeth Brontë"], "answer": "Emily Brontë"},
        {"id": 12, "question": "Who wrote 'The Catcher in the Rye'?", "options": ["J.D. Salinger", "John Steinbeck", "Mark Twain", "Ernest Hemingway"], "answer": "J.D. Salinger"},
        {"id": 13, "question": "Which author wrote 'Animal Farm'?", "options": ["George Orwell", "Aldous Huxley", "C.S. Lewis", "John Milton"], "answer": "George Orwell"},
        {"id": 14, "question": "Who is the main character in 'Harry Potter'?", "options": ["Ron Weasley", "Hermione Granger", "Harry Potter", "Draco Malfoy"], "answer": "Harry Potter"},
        {"id": 15, "question": "Who wrote 'To Kill a Mockingbird'?", "options": ["Harper Lee", "Margaret Mitchell", "Toni Morrison", "Alice Walker"], "answer": "Harper Lee"},
        {"id": 16, "question": "Who wrote the poem 'The Raven'?", "options": ["Walt Whitman", "Edgar Allan Poe", "Robert Frost", "T.S. Eliot"], "answer": "Edgar Allan Poe"},
        {"id": 17, "question": "Who is the author of 'The Divine Comedy'?", "options": ["Dante Alighieri", "Homer", "Virgil", "Chaucer"], "answer": "Dante Alighieri"},
        {"id": 18, "question": "Who created the detective Hercule Poirot?", "options": ["Arthur Conan Doyle", "Agatha Christie", "Dorothy Sayers", "Rex Stout"], "answer": "Agatha Christie"},
        {"id": 19, "question": "What is the first book of the Bible?", "options": ["Exodus", "Genesis", "Leviticus", "Numbers"], "answer": "Genesis"},
        {"id": 20, "question": "Who wrote 'Les Misérables'?", "options": ["Victor Hugo", "Alexandre Dumas", "Molière", "Gustave Flaubert"], "answer": "Victor Hugo"},
        {"id": 21, "question": "Which Shakespeare play features the character Macbeth?", "options": ["Othello", "King Lear", "Macbeth", "Hamlet"], "answer": "Macbeth"},
        {"id": 22, "question": "Who wrote 'Frankenstein'?", "options": ["Mary Shelley", "Bram Stoker", "Emily Brontë", "Jane Austen"], "answer": "Mary Shelley"},
        {"id": 23, "question": "Who wrote 'A Tale of Two Cities'?", "options": ["Mark Twain", "Charles Dickens", "Thomas Hardy", "Oscar Wilde"], "answer": "Charles Dickens"},
        {"id": 24, "question": "Who is the author of 'The Hobbit'?", "options": ["C.S. Lewis", "J.R.R. Tolkien", "George R.R. Martin", "Philip Pullman"], "answer": "J.R.R. Tolkien"},
        {"id": 25, "question": "Who wrote 'The Chronicles of Narnia'?", "options": ["J.R.R. Tolkien", "C.S. Lewis", "Philip Pullman", "J.K. Rowling"], "answer": "C.S. Lewis"},
        {"id": 26, "question": "Who wrote 'Moby Dick'?", "options": ["Nathaniel Hawthorne", "Herman Melville", "Mark Twain", "Jack London"], "answer": "Herman Melville"},
        {"id": 27, "question": "Who wrote 'Jane Eyre'?", "options": ["Emily Brontë", "Charlotte Brontë", "Mary Shelley", "Elizabeth Gaskell"], "answer": "Charlotte Brontë"},
        {"id": 28, "question": "Who wrote 'Dracula'?", "options": ["Mary Shelley", "Bram Stoker", "Oscar Wilde", "Arthur Conan Doyle"], "answer": "Bram Stoker"},
        {"id": 29, "question": "Which Shakespeare play includes the line 'All the world’s a stage'?", "options": ["Hamlet", "Macbeth", "As You Like It", "The Tempest"], "answer": "As You Like It"},
        {"id": 30, "question": "Who wrote 'The Alchemist'?", "options": ["Paulo Coelho", "Gabriel García Márquez", "Khaled Hosseini", "Orhan Pamuk"], "answer": "Paulo Coelho"},
        {"id": 31, "question": "Who is the author of 'The Picture of Dorian Gray'?", "options": ["Oscar Wilde", "George Eliot", "Charles Dickens", "Thomas Hardy"], "answer": "Oscar Wilde"},
        {"id": 32, "question": "Who wrote 'Gone with the Wind'?", "options": ["Harper Lee", "Margaret Mitchell", "Toni Morrison", "Louisa May Alcott"], "answer": "Margaret Mitchell"},
        {"id": 33, "question": "Who wrote 'The Grapes of Wrath'?", "options": ["Ernest Hemingway", "John Steinbeck", "F. Scott Fitzgerald", "William Faulkner"], "answer": "John Steinbeck"},
        {"id": 34, "question": "What is the pen name of Samuel Langhorne Clemens?", "options": ["Lewis Carroll", "Mark Twain", "George Eliot", "O. Henry"], "answer": "Mark Twain"},
        {"id": 35, "question": "Who wrote 'The Canterbury Tales'?", "options": ["William Shakespeare", "Geoffrey Chaucer", "John Milton", "Thomas More"], "answer": "Geoffrey Chaucer"},
        {"id": 36, "question": "Which book begins with 'Call me Ishmael'?", "options": ["Moby Dick", "The Old Man and the Sea", "Treasure Island", "Robinson Crusoe"], "answer": "Moby Dick"},
        {"id": 37, "question": "Who wrote 'Paradise Lost'?", "options": ["John Milton", "William Blake", "Alexander Pope", "Samuel Johnson"], "answer": "John Milton"},
        {"id": 38, "question": "Who wrote 'The Old Man and the Sea'?", "options": ["John Steinbeck", "Ernest Hemingway", "Jack London", "F. Scott Fitzgerald"], "answer": "Ernest Hemingway"},
        {"id": 39, "question": "Who wrote 'The Road Not Taken'?", "options": ["Robert Frost", "William Wordsworth", "T.S. Eliot", "W.B. Yeats"], "answer": "Robert Frost"},
        {"id": 40, "question": "Who wrote 'Oliver Twist'?", "options": ["Mark Twain", "Charles Dickens", "H.G. Wells", "Lewis Carroll"], "answer": "Charles Dickens"},
        {"id": 41, "question": "Who wrote 'The Jungle Book'?", "options": ["Rudyard Kipling", "C.S. Lewis", "George Orwell", "Roald Dahl"], "answer": "Rudyard Kipling"},
        {"id": 42, "question": "Who wrote 'A Christmas Carol'?", "options": ["Charles Dickens", "Lewis Carroll", "Oscar Wilde", "Jane Austen"], "answer": "Charles Dickens"},
        {"id": 43, "question": "Who wrote 'Crime and Punishment'?", "options": ["Leo Tolstoy", "Fyodor Dostoevsky", "Anton Chekhov", "Maxim Gorky"], "answer": "Fyodor Dostoevsky"},
        {"id": 44, "question": "Who wrote 'War and Peace'?", "options": ["Leo Tolstoy", "Anton Chekhov", "Ivan Turgenev", "Vladimir Nabokov"], "answer": "Leo Tolstoy"},
        {"id": 45, "question": "Who wrote 'The Call of the Wild'?", "options": ["Jack London", "Ernest Hemingway", "John Steinbeck", "Rudyard Kipling"], "answer": "Jack London"},
        {"id": 46, "question": "Who wrote 'Don Juan'?", "options": ["Lord Byron", "John Keats", "Percy Shelley", "William Blake"], "answer": "Lord Byron"},
        {"id": 47, "question": "Who wrote 'The Color Purple'?", "options": ["Toni Morrison", "Alice Walker", "Maya Angelou", "Zora Neale Hurston"], "answer": "Alice Walker"},
        {"id": 48, "question": "Who is the author of 'The Metamorphosis'?", "options": ["Franz Kafka", "Albert Camus", "Jean-Paul Sartre", "Leo Tolstoy"], "answer": "Franz Kafka"},
        {"id": 49, "question": "Who wrote 'The Stranger'?", "options": ["Albert Camus", "Franz Kafka", "Jean-Paul Sartre", "George Orwell"], "answer": "Albert Camus"},
        {"id": 50, "question": "Who wrote 'The Little Prince'?", "options": ["Antoine de Saint-Exupéry", "Hans Christian Andersen", "Lewis Carroll", "Roald Dahl"], "answer": "Antoine de Saint-Exupéry"}
    ],
    "Technology": [
        {"id": 1, "question": "Who is known as the father of computers?", "options": ["Alan Turing", "Charles Babbage", "Bill Gates", "Steve Jobs"], "answer": "Charles Babbage"},
        {"id": 2, "question": "What does 'CPU' stand for?", "options": ["Central Process Unit", "Central Processing Unit", "Computer Personal Unit", "Central Power Unit"], "answer": "Central Processing Unit"},
        {"id": 3, "question": "Which company developed the Windows operating system?", "options": ["Apple", "Microsoft", "Google", "IBM"], "answer": "Microsoft"},
        {"id": 4, "question": "What does 'HTML' stand for?", "options": ["Hyperlinks and Text Markup Language", "Hyper Text Markup Language", "Home Tool Markup Language", "Hyper Tool Managing Language"], "answer": "Hyper Text Markup Language"},
        {"id": 5, "question": "Who founded Microsoft?", "options": ["Steve Jobs", "Bill Gates", "Mark Zuckerberg", "Elon Musk"], "answer": "Bill Gates"},
        {"id": 6, "question": "What is the brain of the computer?", "options": ["RAM", "Monitor", "CPU", "Keyboard"], "answer": "CPU"},
        {"id": 7, "question": "Which programming language is used for web development along with HTML and CSS?", "options": ["C", "Java", "Python", "JavaScript"], "answer": "JavaScript"},
        {"id": 8, "question": "What does 'AI' stand for?", "options": ["Automatic Input", "Artificial Intelligence", "Advanced Internet", "Applied Integration"], "answer": "Artificial Intelligence"},
        {"id": 9, "question": "Who founded Apple Inc.?", "options": ["Elon Musk", "Jeff Bezos", "Steve Jobs", "Bill Gates"], "answer": "Steve Jobs"},
        {"id": 10, "question": "What is the full form of 'URL'?", "options": ["Uniform Resource Locator", "Uniform Return Link", "Universal Resource Link", "Universal Route Locator"], "answer": "Uniform Resource Locator"},
        {"id": 11, "question": "Which device is used to store data permanently?", "options": ["RAM", "Hard Disk", "Cache", "Register"], "answer": "Hard Disk"},
        {"id": 12, "question": "Which company developed the Android operating system?", "options": ["Google", "Apple", "Microsoft", "IBM"], "answer": "Google"},
        {"id": 13, "question": "What is the full form of 'USB'?", "options": ["Universal Serial Bus", "Universal System Bus", "United Serial Bus", "Universal Setup Base"], "answer": "Universal Serial Bus"},
        {"id": 14, "question": "Which programming language is mainly used for artificial intelligence?", "options": ["Python", "C", "HTML", "COBOL"], "answer": "Python"},
        {"id": 15, "question": "Which technology is used in contactless payments?", "options": ["NFC", "Bluetooth", "Wi-Fi", "Infrared"], "answer": "NFC"},
        {"id": 16, "question": "What does 'HTTP' stand for?", "options": ["HyperText Transfer Protocol", "Hyper Transfer Text Process", "High Transfer Text Protocol", "Hyper Text Translate Process"], "answer": "HyperText Transfer Protocol"},
        {"id": 17, "question": "What is the main function of an operating system?", "options": ["Manage hardware and software", "Perform calculations", "Display graphics", "Connect to the Internet"], "answer": "Manage hardware and software"},
        {"id": 18, "question": "Which company created the iPhone?", "options": ["Samsung", "Apple", "Google", "Nokia"], "answer": "Apple"},
        {"id": 19, "question": "What does 'IoT' stand for?", "options": ["Internet of Tools", "Internet of Things", "Integration of Technology", "Input of Transmission"], "answer": "Internet of Things"},
        {"id": 20, "question": "Which social media platform is owned by Meta?", "options": ["Snapchat", "Twitter", "Instagram", "YouTube"], "answer": "Instagram"},
        {"id": 21, "question": "Who is the CEO of Tesla and SpaceX?", "options": ["Bill Gates", "Jeff Bezos", "Elon Musk", "Sundar Pichai"], "answer": "Elon Musk"},
        {"id": 22, "question": "What does 'GPU' stand for?", "options": ["General Processing Unit", "Graphics Processing Unit", "Graphical Power Unit", "Global Processing Unit"], "answer": "Graphics Processing Unit"},
        {"id": 23, "question": "Which company developed the Chrome browser?", "options": ["Microsoft", "Apple", "Google", "Mozilla"], "answer": "Google"},
        {"id": 24, "question": "What is the main function of RAM?", "options": ["Store data permanently", "Store temporary data", "Display graphics", "Control output devices"], "answer": "Store temporary data"},
        {"id": 25, "question": "What does 'PDF' stand for?", "options": ["Portable Document Format", "Public Data File", "Portable Data Folder", "Personal Document File"], "answer": "Portable Document Format"},
        {"id": 26, "question": "What is the name of the first mechanical computer?", "options": ["Analytical Engine", "Abacus", "ENIAC", "Mark I"], "answer": "Analytical Engine"},
        {"id": 27, "question": "Which company made the first computer mouse?", "options": ["Apple", "IBM", "Xerox", "Microsoft"], "answer": "Xerox"},
        {"id": 28, "question": "What does 'VPN' stand for?", "options": ["Virtual Private Network", "Virtual Public Network", "Verified Private Node", "Virtual Process Network"], "answer": "Virtual Private Network"},
        {"id": 29, "question": "Which company created the search engine 'Bing'?", "options": ["Google", "Yahoo", "Microsoft", "IBM"], "answer": "Microsoft"},
        {"id": 30, "question": "Which programming language was developed by Guido van Rossum?", "options": ["Python", "C++", "Java", "Perl"], "answer": "Python"},
        {"id": 31, "question": "What is the full form of 'SQL'?", "options": ["Structured Query Language", "System Query Logic", "Sequential Query Link", "System Question Language"], "answer": "Structured Query Language"},
        {"id": 32, "question": "Which part of a computer is responsible for calculations?", "options": ["ALU", "CU", "RAM", "ROM"], "answer": "ALU"},
        {"id": 33, "question": "What does 'Wi-Fi' stand for?", "options": ["Wireless Fidelity", "Wide Frequency", "Wired Finder", "Wireless Finder"], "answer": "Wireless Fidelity"},
        {"id": 34, "question": "Which software is used to browse the internet?", "options": ["Compiler", "Browser", "Word Processor", "Debugger"], "answer": "Browser"},
        {"id": 35, "question": "Which company developed Java programming language?", "options": ["Microsoft", "Sun Microsystems", "Apple", "Google"], "answer": "Sun Microsystems"},
        {"id": 36, "question": "Which technology is used in blockchain?", "options": ["Distributed Ledger", "Central Database", "Private Server", "Encryption Only"], "answer": "Distributed Ledger"},
        {"id": 37, "question": "Which one is a cloud storage service?", "options": ["Dropbox", "Skype", "Zoom", "Slack"], "answer": "Dropbox"},
        {"id": 38, "question": "What is the full form of 'BIOS'?", "options": ["Basic Input Output System", "Binary Input Output Signal", "Base Internal Operating Setup", "Basic Integrated Output System"], "answer": "Basic Input Output System"},
        {"id": 39, "question": "What is the main function of an antivirus?", "options": ["Protect computer from malware", "Increase internet speed", "Improve graphics", "Manage files"], "answer": "Protect computer from malware"},
        {"id": 40, "question": "Which company owns YouTube?", "options": ["Amazon", "Google", "Meta", "Microsoft"], "answer": "Google"},
        {"id": 41, "question": "What does 'URL' stand for in websites?", "options": ["Uniform Resource Locator", "Universal Router Link", "Unique Resource Locator", "Unified Routing Line"], "answer": "Uniform Resource Locator"},
        {"id": 42, "question": "Which device connects a computer to the internet?", "options": ["Router", "Monitor", "Printer", "Keyboard"], "answer": "Router"},
        {"id": 43, "question": "Which company developed Linux?", "options": ["Linus Torvalds", "IBM", "Apple", "Google"], "answer": "Linus Torvalds"},
        {"id": 44, "question": "Which is not an operating system?", "options": ["Linux", "Windows", "Python", "MacOS"], "answer": "Python"},
        {"id": 45, "question": "What does '5G' stand for?", "options": ["Fifth Generation", "Fast Global", "Fifth Gateway", "Full Generation"], "answer": "Fifth Generation"},
        {"id": 46, "question": "Which programming language is used for data science?", "options": ["Python", "HTML", "PHP", "CSS"], "answer": "Python"},
        {"id": 47, "question": "What does 'CAD' stand for in design technology?", "options": ["Computer-Aided Design", "Central Application Database", "Computer Algorithmic Design", "Circuit Analysis Data"], "answer": "Computer-Aided Design"},
        {"id": 48, "question": "What is the full form of 'IP' in IP address?", "options": ["Internet Protocol", "Internal Process", "International Program", "Internet Provider"], "answer": "Internet Protocol"},
        {"id": 49, "question": "Which company developed the first smartphone?", "options": ["IBM", "Apple", "Nokia", "Samsung"], "answer": "IBM"},
        {"id": 50, "question": "Which computer virus spreads by email attachments?", "options": ["Worm", "Trojan", "Spyware", "Ransomware"], "answer": "Worm"}
    ]
}

category_info = {
    "History": { "icon": "📜", "description": "Journey through time and test your knowledge of the past." },
    "Biology": { "icon": "🧬", "description": "Explore the fascinating world of living organisms." },
    "Science": { "icon": "🔬", "description": "From atoms to galaxies, challenge your scientific mind." },
    "Geography": { "icon": "🌍", "description": "Discover the world, its countries, and natural wonders." },
    "Literature": { "icon": "📚", "description": "Delve into the classic world of books and authors." },
    "Technology": { "icon": "💻", "description": "Explore computers, gadgets, and the world of the internet." }
}

# --- AUTH ROUTES (LOGIN / REGISTER) ---

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    # Secure password hashing
    hashed_password = generate_password_hash(password)

    try:
        conn = get_db_connection()
        conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', 
                     (username, hashed_password))
        conn.commit()
        conn.close()
        return jsonify({"message": "User created successfully"}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Username already exists"}), 409
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()

    if user and check_password_hash(user['password'], password):
        return jsonify({"message": "Login successful", "username": username}), 200
    else:
        return jsonify({"error": "Invalid username or password"}), 401

# --- QUIZ ROUTES ---

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Endpoint to get the list of categories and their info."""
    return jsonify(category_info)

@app.route('/api/quiz/<category_name>', methods=['GET'])
def get_quiz(category_name):
    """
    Endpoint to get questions. 
    Supports filtering by ?difficulty=Easy/Medium/Hard.
    """
    difficulty_filter = request.args.get('difficulty') # Get from URL parameters
    questions_list = quiz_data.get(category_name)
    
    if not questions_list:
        return jsonify({"error": "Category not found"}), 404
    
    final_pool = []
    
    # Logic to filter by difficulty.
    # Note: We assign random difficulty temporarily since the hardcoded data lacks tags.
    for q in questions_list:
        q_diff = q.get('difficulty')
        if not q_diff:
            q_diff = random.choice(["Easy", "Medium", "Hard"])
            q['difficulty'] = q_diff 
            
        if difficulty_filter and difficulty_filter != 'All':
            if q_diff == difficulty_filter:
                final_pool.append(q)
        else:
            final_pool.append(q)

    # Fallback: if filter resulted in 0 questions, return full mixed list
    if not final_pool:
        final_pool = questions_list

    random.shuffle(final_pool)
    return jsonify(final_pool[:10])

# --- LEADERBOARD ROUTES ---

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    """Get top 10 scores from SQLite."""
    try:
        conn = get_db_connection()
        rows = conn.execute('SELECT * FROM leaderboard ORDER BY score DESC LIMIT 10').fetchall()
        conn.close()
        # Convert rows to dicts
        leaderboard_data = [dict(row) for row in rows]
        return jsonify(leaderboard_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/leaderboard', methods=['POST'])
def update_leaderboard():
    """Save a new score to SQLite."""
    new_score = request.json
    if not new_score or 'name' not in new_score or 'score' not in new_score:
        return jsonify({"error": "Invalid score data"}), 400
    
    try:
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO leaderboard (name, score, category, difficulty) VALUES (?, ?, ?, ?)',
            (new_score['name'], new_score['score'], new_score.get('category'), new_score.get('difficulty', 'Mixed'))
        )
        conn.commit()
        conn.close()
        return jsonify({"message": "Score saved"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
