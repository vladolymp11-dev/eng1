#!/usr/bin/env python3
import json, requests, time, os
from pathlib import Path
from PIL import Image, ImageDraw
from io import BytesIO

WORDS_FILE = "words.json"
IMAGES_DIR = Path("media/images")
ATTRIBUTION_FILE = "media/image_attribution.json"
HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}

ABSTRACT_WORDS = {"and", "go", "goodbye", "hello", "how are you?", "i", "let's", "me", "my", "what's your name?", "you", "in", "it", "on", "our", "their", "them", "us", "very", "want", "nice", "yes", "no", "where", "too", "make", "lovely", "please", "thank you!", "fine, thanks!", "what's this?", "how old are you?", "what's your favourite food?", "what's the weather like?", "they", "he", "she", "can", "have fun", "his", "under", "today", "lie", "song", "music", "magic", "cool", "warm", "yummy", "pretty", "wonderful", "popular", "different", "clever", "especially", "all kinds of", "crazy about", "gnome", "north", "south", "seaside", "pick", "give", "help", "meet", "souvenir", "russia", "russian", "uk", "great britain", "english", "colour", "fair hair", "dark hair"}

SEARCH_QUERIES = {
    "table": "dining table", "tree house": "treehouse", "bird house": "birdhouse", "green house": "greenhouse", "country house": "country house exterior",
    "shelf": "bookshelf", "toy box": "toy box storage", "jack-in-the-box": "jack in the box toy", "puppet": "hand puppet", "toy soldier": "toy soldier figurine", "doll": "doll toy",
    "t-shirt": "t-shirt", "shorts": "shorts clothing", "jeans": "blue jeans", "skirt": "skirt", "coat": "winter coat", "hat": "hat", "shoes": "shoes", "socks": "socks", "jacket": "jacket", "dress": "dress", "shirt": "shirt", "pants": "pants", "boots": "boots", "gloves": "gloves", "scarf": "scarf",
    "chips": "french fries", "ice cream": "ice cream cone", "orange juice": "orange juice", "pizza": "pizza", "sandwich": "sandwich", "cake": "birthday cake", "pie": "pie", "biscuit": "biscuit", "chocolate": "chocolate bar", "burger": "hamburger", "soup": "soup bowl", "water": "glass of water", "tea": "cup of tea", "coffee": "cup of coffee",
    "bird": "bird", "fish": "fish", "frog": "frog", "horse": "horse", "lion": "lion", "tiger": "tiger", "bear": "bear", "elephant": "elephant", "monkey": "monkey", "panda": "giant panda", "kangaroo": "kangaroo", "hamster": "hamster", "parrot": "parrot", "turtle": "turtle", "goldfish": "goldfish", "teddy bear": "teddy bear plush toy",
    "beach": "beach", "sea": "sea", "river": "river", "lake": "lake", "forest": "forest", "desert": "desert", "island": "island", "mountain": "mountain", "cloud": "cloud", "rain": "rain", "snow": "snow", "sun": "sun", "flower": "flower", "tree": "tree", "grass": "grass", "sky": "sky",
    "happy": "happy smiling face", "sad": "sad face", "angry": "angry face", "scared": "scared face", "tired": "tired face", "excited": "excited face", "bored": "bored face", "lovely": "beautiful", "beautiful": "beautiful", "cute": "cute", "wonderful": "wonderful",
    "shop": "shop store", "school": "school building", "park": "park", "zoo": "zoo", "farm": "farm", "circus": "circus tent", "town": "town", "village": "village", "country": "countryside", "garden": "garden", "camp": "camping", "living room": "living room interior", "bird house": "birdhouse",
    "dance": "dancing", "jump": "jumping", "run": "running", "sing": "singing", "swim": "swimming", "fly": "flying", "climb": "climbing", "eat": "eating", "drink": "drinking", "sleep": "sleeping", "read": "reading", "write": "writing", "draw": "drawing", "paint": "painting", "cook": "cooking", "play": "playing", "put on": "putting on clothes", "take off": "taking off clothes", "wear": "wearing clothes", "look at": "looking at", "see": "seeing", "open": "opening", "close": "closing", "walk": "walking", "stand up": "standing up", "sit down": "sitting down",
    "car": "car", "bus": "bus", "bike": "bicycle", "train": "train", "plane": "airplane", "boat": "boat",
    "book": "book", "pen": "pen", "pencil": "pencil", "bag": "bag", "camera": "camera", "phone": "smartphone", "computer": "computer", "TV": "television", "clock": "clock", "watch": "watch", "key": "key", "umbrella": "umbrella", "ball": "ball",
    "eye": "eye", "ear": "ear", "nose": "nose", "hand": "hand", "foot": "foot", "head": "head", "mouth": "mouth", "teeth": "teeth", "hair": "hair",
}

HEADERS = {"User-Agent": "Spotlight2AnkiDeckBuilder/1.0 (educational non-commercial use)"}