# # ============================================================
# #   JARVIS AI Assistant v8.10  —  For Prateek
# #   NEW IN v8.10:
# #     ✅ SPEED TYPE   — "jarvis type karo hello" → cursor pe type
# #                       "jarvis dictation mode" → continuous typing
# #     ✅ AI STORY     — "jarvis kahani sunao" → turn-by-turn AI story
# #     ✅ EMAIL READER — "jarvis emails padhna" → Gmail inbox padhna
# #                       "jarvis email bhejo" → voice se email bhejo
# #                       (GMAIL_ADDRESS + GMAIL_APP_PASS config mein dalo)
# #     ✅ SHORTCUTS    — "jarvis shortcut add karo" → apna shortcut banao
# #                       "jarvis [shortcut naam]" → run karo
# #     ✅ MOOD MUSIC   — "jarvis sad music" / "jarvis study music"
# #                       20+ moods supported!
# #   ──────────────────────────────────────────────────────────
# #   v8.10: open file fix, jarvis word zaroor
# #   v8.5: silent mode, compact face
# #   v8.1: Gemini fix, WhatsApp fix, smooth speech
# #   ✅ FIX 1: Startup 30 sec → ~10 sec (wish_me background mein)
# #   ✅ FIX 2: Band karne ke baad dobara active hoga (sys.exit remove)
# # ============================================================

# import speech_recognition as sr
# import datetime, wikipedia, webbrowser, os, time
# import random, sys, threading, math, re, subprocess, json
# import tkinter as tk
# import requests

# OWNER_NAME      = "Prateek"
# ASSISTANT_NAME  = "Jarvis"
# GEMINI_API_KEY  = "AIzaSyAJqLb1ttywPfAI7BYV4umJ0T_YQ7gUO6M"
# NEWS_API_KEY    = "6c42d7df40f948589847947109a9106f"
# WEATHER_API_KEY = "1ecc55004efec9f3802c0eb666689233"
# DEFAULT_CITY    = "Jabalpur"
# MEMORY_FILE     = "jarvis_memory.json"
# ELEVENLABS_API_KEY  = ""
# ELEVENLABS_VOICE_ID = "pNInz6obpgDQGcFmaJgB"

# STATE = {
#     "mode"        : "idle",
#     "text"        : "Say  Hey Jarvis  to wake me up",
#     "running"     : True,
#     "stop_speak"  : False,
#     "conv_mode"   : False,
#     "lang"        : "en",
#     "quiz_mode"   : False,
#     "silent_mode" : False,  # v8.5 NEW
# }
# _tts_process = None
# _speak_lock  = threading.Lock()

# def load_memory():
#     try:
#         if os.path.exists(MEMORY_FILE):
#             with open(MEMORY_FILE,"r",encoding="utf-8") as f: return json.load(f)
#     except: pass
#     return {"preferences":{},"notes":[]}

# def save_memory(mem):
#     try:
#         with open(MEMORY_FILE,"w",encoding="utf-8") as f: json.dump(mem,f,indent=2,ensure_ascii=False)
#     except Exception as e: print(f"[MEMORY ERROR]: {e}")

# MEMORY = load_memory()

# def handle_memory_command(q):
#     q_low = q.lower().strip()
#     save_kw = ['remember','yaad rakhna','note karo','save karo','note kar','save kar']
#     if any(k in q_low for k in save_kw):
#         cleaned = q_low
#         for k in sorted(save_kw,key=len,reverse=True): cleaned = cleaned.replace(k,'',1).strip()
#         cleaned = re.sub(r'^(?:my|mera|meri)\s+','',cleaned).strip()
#         m = re.search(r'^(.+?)\s+(?:is|hai|=)\s+(.+)$',cleaned,re.IGNORECASE)
#         if m:
#             key=m.group(1).strip(); val=m.group(2).strip()
#             MEMORY["preferences"][key]=val; save_memory(MEMORY)
#             speak(r(f"Got it! Your {key} is {val}.",f"Yaad kar liya! Tumhara {key} hai {val}.")); return
#         speak(r("Please say: remember my X is Y","Bolo: remember my X is Y")); return
#     recall_kw = ['what is my',"what's my",'mera','meri','tumhara','batao mera']
#     if any(k in q_low for k in recall_kw):
#         cleaned = q_low
#         for k in sorted(recall_kw,key=len,reverse=True): cleaned = cleaned.replace(k,'',1).strip()
#         cleaned = re.sub(r'\s*(?:kya hai|hai kya|batao|bata|tell me)\s*$','',cleaned).strip()
#         cleaned = re.sub(r'\b(?:favourite|favorite)\b','',cleaned).strip()
#         key = cleaned
#         val = MEMORY["preferences"].get(key,'')
#         if not val:
#             for k,v in MEMORY["preferences"].items():
#                 if key in k or k in key: val=v; key=k; break
#         if val: speak(r(f"Your {key} is {val}.",f"Tumhara {key} hai {val}."))
#         else:
#             all_keys = list(MEMORY["preferences"].keys())
#             if all_keys: speak(r(f"I don't have {key} saved. I remember: {', '.join(all_keys)}.",f"{key} save nahi hai. Mujhe yaad hai: {', '.join(all_keys)}."))
#             else: speak(r("I haven't saved anything yet.","Abhi kuch save nahi kiya."))
#         return
#     speak(r("What should I remember? Say: remember my colour is blue","Kya yaad rakhu? Kaho: remember my colour is blue"))

# _active_reminders = []

# def _fire_reminder(msg): speak(r(f"Reminder {OWNER_NAME}! {msg}",f"Yaad dilana {OWNER_NAME}! {msg}"))

# def set_reminder(q):
#     min_pat = re.search(r'(\d+)\s*(?:minute|min|minat|minutes?)\s*(?:mein|baad|me|after)?(?:.*?)(?:yaad dilana|remind me|reminder)?\s*(.*)',q,re.IGNORECASE)
#     time_pat = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm|baje)(?:.*?)(?:yaad dilana|remind me)?(?:\s+(?:to|ki|that))?\s*(.*)',q,re.IGNORECASE)
#     if min_pat and any(w in q for w in ['minute','min','minat']):
#         mins=int(min_pat.group(1)); msg=min_pat.group(2).strip() or "kuch karna tha"
#         t=threading.Timer(mins*60,_fire_reminder,args=[msg]); t.daemon=True; t.start(); _active_reminders.append(t)
#         speak(r(f"Okay! Reminding you about '{msg}' in {mins} minutes.",f"Theek hai! {mins} minute baad '{msg}' yaad dilaunga.")); return
#     if time_pat:
#         hr=int(time_pat.group(1)); mn=int(time_pat.group(2) or 0); ap=time_pat.group(3).lower(); msg=(time_pat.group(4) or "kuch karna tha").strip()
#         if ap=='pm' and hr!=12: hr+=12
#         if ap=='am' and hr==12: hr=0
#         now=datetime.datetime.now(); rem=now.replace(hour=hr,minute=mn,second=0,microsecond=0)
#         if rem<now: rem+=datetime.timedelta(days=1)
#         t=threading.Timer((rem-now).total_seconds(),_fire_reminder,args=[msg]); t.daemon=True; t.start(); _active_reminders.append(t)
#         speak(r(f"Reminder set for {hr}:{mn:02d} - {msg}.",f"{hr}:{mn:02d} baje reminder set! - {msg}.")); return
#     speak(r("When and what should I remind you about?","Kab aur kisliye yaad dilana hai?"))

# def daily_briefing():
#     speak(r(f"Good morning {OWNER_NAME}! Here is your daily briefing.",f"Good morning {OWNER_NAME}! Aaj ka briefing sun lo."))
#     get_time(); get_date(); time.sleep(0.2); get_weather(DEFAULT_CITY); time.sleep(0.2)
#     if not STATE["stop_speak"]: get_news()

# def get_battery_status():
#     try:
#         import psutil; b=psutil.sensors_battery()
#         if b is None: speak(r("No battery found.","Battery nahi mili.")); return
#         pct=int(b.percent); status=r("charging","charging") if b.power_plugged else r("on battery","battery pe")
#         speak(r(f"Battery is at {pct} percent, {status}.",f"Battery {pct} percent hai, {status}."))
#     except ImportError: speak("Install psutil: pip install psutil")
#     except: speak(r("Could not read battery.","Battery info nahi mili."))

# def _battery_watcher():
#     try:
#         import psutil; alerted=False
#         while STATE["running"]:
#             b=psutil.sensors_battery()
#             if b and not b.power_plugged:
#                 pct=int(b.percent)
#                 if pct<=20 and not alerted:
#                     speak(r(f"Warning! Battery is at {pct} percent. Please plug in the charger.",f"Warning {OWNER_NAME}! Battery sirf {pct} percent bachi hai. Charger lagao!"))
#                     alerted=True
#                 elif pct>25: alerted=False
#             time.sleep(120)
#     except: pass

# def get_cricket_score():
#     try:
#         headers={"User-Agent":"Mozilla/5.0"}; resp=requests.get("https://www.cricbuzz.com/cricket-match/live-scores",headers=headers,timeout=6)
#         scores=re.findall(r'>([A-Z]{2,4})\s*</span>.*?>([\d/]+)\s*\(',resp.text[:50000])
#         if scores:
#             result=", ".join([f"{t}: {s}" for t,s in scores[:4]]); speak(r(f"Live cricket scores: {result}",f"Cricket scores: {result}"))
#         else: speak(r("Opening Cricbuzz.","Cricbuzz khol raha hoon.")); open_in_chrome("https://www.cricbuzz.com/cricket-match/live-scores")
#     except: speak(r("Opening Cricbuzz.","Cricbuzz khol raha hoon.")); open_in_chrome("https://www.cricbuzz.com/cricket-match/live-scores")

# CRYPTO_MAP={'bitcoin':'bitcoin','btc':'bitcoin','ethereum':'ethereum','eth':'ethereum','dogecoin':'dogecoin','doge':'dogecoin','solana':'solana','sol':'solana','xrp':'ripple','ripple':'ripple','bnb':'binancecoin'}

# def get_crypto_price(coin):
#     coin_id=CRYPTO_MAP.get(coin.lower().strip(),coin.lower().replace(' ','-'))
#     try:
#         data=requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=inr,usd",timeout=6).json()
#         if coin_id in data:
#             inr=data[coin_id].get('inr','N/A'); usd=data[coin_id].get('usd','N/A')
#             speak(r(f"{coin.title()} price: {usd} dollars or {inr} rupees.",f"{coin.title()} ka price {usd} dollar ya {inr} rupaye hai."))
#         else: speak(r(f"Could not find {coin} price.",f"{coin} ka price nahi mila."))
#     except: speak(r("Price service unavailable.","Price nahi mil rahi."))

# def get_stock_price(symbol):
#     try:
#         symbol=symbol.upper().strip(); ns_sym=symbol+".NS" if '.' not in symbol else symbol
#         data=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{ns_sym}?interval=1d&range=1d",headers={"User-Agent":"Mozilla/5.0"},timeout=6).json()
#         price=data['chart']['result'][0]['meta']['regularMarketPrice']; curr=data['chart']['result'][0]['meta']['currency']
#         speak(r(f"{symbol} stock price is {price:.2f} {curr}.",f"{symbol} ka price hai {price:.2f} {curr}."))
#     except: speak(r(f"Opening stock info for {symbol}.",f"{symbol} ka stock browser mein khol raha hoon.")); open_in_chrome(f"https://finance.yahoo.com/quote/{symbol}")

# def handle_price_command(q):
#     for c in CRYPTO_MAP:
#         if c in q: get_crypto_price(c); return
#     pat=re.search(r'(?:price of|stock price|share price|ka price|ka stock)\s+([a-zA-Z.]+)',q,re.IGNORECASE)
#     if pat: get_stock_price(pat.group(1)); return
#     for w in q.split():
#         if w.isupper() and len(w)>=2: get_stock_price(w); return
#     speak(r("Which stock or crypto?","Kaun sa stock ya crypto check karu?"))

# def get_word_meaning(word, force_hindi=False):
#     word = word.strip()
#     try:
#         data = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=5).json()
#         if isinstance(data, list):
#             m       = data[0].get('meanings', [])
#             pt      = m[0].get('partOfSpeech', '') if m else ''
#             eng_def = m[0].get('definitions', [])[0].get('definition', '') if m else ''
#             if STATE["lang"] == "hi" or force_hindi:
#                 try:
#                     import urllib.parse
#                     enc      = urllib.parse.quote(eng_def[:200])
#                     tr       = requests.get(
#                         f"https://api.mymemory.translated.net/get?q={enc}&langpair=en|hi",
#                         timeout=6).json()
#                     hindi_def = tr.get('responseData', {}).get('translatedText', '').strip()
#                     if hindi_def and hindi_def.upper() != "QUERY LENGTH LIMIT EXCEEDED":
#                         speak(f"{word} ka matlab hai: {hindi_def}")
#                     else:
#                         speak(f"{word} ka matlab: {eng_def}")
#                 except:
#                     speak(f"{word} ka matlab: {eng_def}")
#             else:
#                 speak(f"{word}: {pt}. {eng_def}")
#             return
#         speak(r(f"Could not find meaning of {word}.", f"{word} ka matlab nahi mila."))
#     except Exception as e:
#         print(f"[MEANING ERROR]: {e}")
#         speak(r("Dictionary unavailable.", "Dictionary service band hai."))

# LANG_MAP = {'hindi':'hi','english':'en','french':'fr','spanish':'es','german':'de',
#             'japanese':'ja','chinese':'zh','arabic':'ar','russian':'ru','urdu':'ur',
#             'bengali':'bn','tamil':'ta','telugu':'te','marathi':'mr','gujarati':'gu'}

# def translate_text(text, target="hi"):
#     try:
#         import urllib.parse
#         encoded = urllib.parse.quote(text.strip())
#         src = "hi" if target == "en" else "en"
#         data = requests.get(
#             f"https://api.mymemory.translated.net/get?q={encoded}&langpair={src}|{target}",
#             timeout=8).json()
#         t = data.get('responseData', {}).get('translatedText', '').strip()
#         if t and t.upper() != "QUERY LENGTH LIMIT EXCEEDED":
#             speak(r(f"Translation: {t}", f"Translation: {t}"))
#         else:
#             speak(r("Could not translate that.", "Translate nahi hua."))
#     except:
#         speak(r("Translation unavailable.", "Translation service band hai."))

# def handle_translation(q):
#     q2 = q.strip()
#     m = re.search(r'translate\s+(.+?)\s+(?:to|mein|in)\s+(\w+)', q2, re.IGNORECASE)
#     if m:
#         translate_text(m.group(1).strip(), LANG_MAP.get(m.group(2).lower(), 'hi')); return
#     m = re.search(r'(.+?)\s+ko\s+(?:hindi|english)\s+mein', q2, re.IGNORECASE)
#     if m:
#         txt = m.group(1).strip()
#         target = 'en' if 'english' in q2 else 'hi'
#         translate_text(txt, target); return
#     m = re.search(r'(?:what is\s+)?(.+?)\s+in\s+(hindi|english|french|spanish)', q2, re.IGNORECASE)
#     if m:
#         translate_text(m.group(1).strip(), LANG_MAP.get(m.group(2).lower(), 'hi')); return
#     m = re.search(r'(.+?)\s+ka\s+(?:hindi|english)\s+(?:mein\s+)?matlab', q2, re.IGNORECASE)
#     if m:
#         txt = m.group(1).strip()
#         target = 'en' if 'english' in q2 else 'hi'
#         translate_text(txt, target); return
#     m = re.search(r'hindi\s+mein\s+(.+?)\s+kya', q2, re.IGNORECASE)
#     if m:
#         translate_text(m.group(1).strip(), 'hi'); return
#     if 'hindi' in q2:
#         txt = re.sub(r'hindi\s*mein|hindi\s*me\s*batao|hindi\s*translate|hindi\s*mein|ko\s*hindi|hindi', '', q2, flags=re.IGNORECASE).strip()
#         txt = re.sub(r'\b(kaho|batao|bolo|kya|hai|hota|karo|translate|meaning|matlab)\b', '', txt, flags=re.IGNORECASE).strip()
#         if txt: translate_text(txt, 'hi'); return
#     if 'english' in q2:
#         txt = re.sub(r'english\s*mein|english\s*me\s*batao|english\s*translate|english\s*mein|ko\s*english|english', '', q2, flags=re.IGNORECASE).strip()
#         txt = re.sub(r'\b(kaho|batao|bolo|kya|hai|hota|karo|translate|meaning|matlab)\b', '', txt, flags=re.IGNORECASE).strip()
#         if txt: translate_text(txt, 'en'); return
#     speak(r("Say: translate [word] to hindi", "Bolo: [word] ko hindi mein translate karo"))

# GK_QUESTIONS=[("What is the capital of India?","New Delhi"),("Who is known as the Father of the Nation in India?","Mahatma Gandhi"),("What is the largest planet in the solar system?","Jupiter"),("In which year did India gain independence?","1947"),("What is the national animal of India?","Tiger"),("Who invented the telephone?","Alexander Graham Bell"),("What is the chemical symbol for gold?","Au"),("How many states are in India?","28"),("Who wrote India's national anthem?","Rabindranath Tagore"),("What is the smallest planet in the solar system?","Mercury"),("Who was the first person to walk on the moon?","Neil Armstrong"),("What is H2O?","Water"),("In which country was cricket invented?","England"),("What is the speed of light approximately?","300000 kilometers per second"),("Who painted the Mona Lisa?","Leonardo da Vinci")]

# def start_quiz():
#     STATE["quiz_mode"]=True; STATE["text"]="Quiz Mode ON"
#     random.shuffle(GK_QUESTIONS); total=min(5,len(GK_QUESTIONS)); score=0
#     speak(r(f"Quiz time {OWNER_NAME}! {total} questions. Ready?",f"Quiz shuru {OWNER_NAME}! {total} sawaal. Taiyar ho?"))
#     time.sleep(0.3)
#     for i,(question,answer) in enumerate(GK_QUESTIONS[:total],1):
#         if not STATE["running"]: break
#         speak(r(f"Question {i}: {question}",f"Sawaal {i}: {question}"))
#         resp=take_command(timeout=10,phrase_limit=8)
#         if not resp: speak(r(f"Time's up! Answer was {answer}.",f"Time khatam! Jawab tha {answer}.")); continue
#         correct=set(answer.lower().split())&set(resp.lower().split()) or answer.lower() in resp.lower()
#         if correct: score+=1; speak(r("Correct! Well done!",f"Bilkul sahi! Shabash {OWNER_NAME}!"))
#         else: speak(r(f"Wrong! Correct answer: {answer}.",f"Galat! Sahi jawab: {answer}."))
#         time.sleep(0.2)
#     STATE["quiz_mode"]=False; STATE["text"]="Listening..."
#     grade="Amazing!" if score==total else "Good job!" if score>=total//2 else "Keep practicing!"
#     speak(r(f"Quiz over! Score: {score} out of {total}. {grade}",f"Quiz khatam! Score: {score} mein se {total}. "+("Ekdum mast!" if score==total else "Acha kiya!" if score>=total//2 else "Agle baar better!")))

# ROASTS=["Prateek, tum itne slow ho ki even 'loading...' bhi tumse pehle khatam ho jaata hai!","Suno Prateek, tumhara code itna buggy hai ki Stack Overflow bhi nervous ho jaata hai!","Tumhari morning routine dekh ke lagta hai, snooze button tumhara best friend hai!","Prateek, tum WiFi se connected ho lekin brain ka airplane mode on hai kya?","Bhai, tumhara life plan utna clear hai jitna Delhi ki hawa, bilkul unclear!","Gym membership liya tha ya sirf Instagram stories ke liye?","Tumhare jokes itne purane hain ki unpe copyright expire ho chuka hai!"]

# def roast_mode():
#     speak(r(f"Okay {OWNER_NAME}, you asked for it!",f"Theek hai Prateek, tumne maanga!")); time.sleep(0.3); speak(random.choice(ROASTS))

# def search_file(filename):
#     speak(r(f"Searching for {filename} on your PC.",f"{filename} dhundh raha hoon PC pe."))
#     search_dirs=[os.path.expanduser("~\\Desktop"),os.path.expanduser("~\\Documents"),os.path.expanduser("~\\Downloads"),os.path.expanduser("~\\Pictures"),os.path.expanduser("~")]
#     found=[]; fn_lo=filename.lower()
#     for base in search_dirs:
#         try:
#             for root,dirs,files in os.walk(base):
#                 dirs[:]=[d for d in dirs if d not in ['$Recycle.Bin','Windows','AppData']]
#                 for f in files:
#                     if fn_lo in f.lower(): found.append(os.path.join(root,f))
#                 if len(found)>=5: break
#         except: pass
#         if len(found)>=5: break
#     if found:
#         speak(r(f"Found {len(found)} file. Opening the first one.",f"{len(found)} file mili. Pehli wali khol raha hoon.")); os.startfile(found[0])
#     else: speak(r(f"Could not find {filename}.",f"{filename} nahi mila PC pe."))

# FILE_EXT_MAP = {
#     'python':'.py','py':'.py','text':'.txt','txt':'.txt','pdf':'.pdf',
#     'word':'.docx','doc':'.docx','excel':'.xlsx','sheet':'.xlsx',
#     'image':'.jpg','photo':'.jpg','picture':'.jpg','video':'.mp4',
#     'audio':'.mp3','music':'.mp3','html':'.html','webpage':'.html',
#     'css':'.css','java':'.java','cpp':'.cpp','json':'.json',
#     'zip':'.zip','powerpoint':'.pptx','presentation':'.pptx',
# }

# def _is_file_command(q):
#     if re.search(r'\b\w+\.\w{2,5}\b', q): return True
#     for k in FILE_EXT_MAP:
#         if k in q.split(): return True
#         if f'{k} file' in q: return True
#     return False

# def open_file_by_name(q):
#     q_clean = q.lower().strip()
#     for rem in ['open ','kholo ','launch ','start karo ','chalu karo ']: q_clean=q_clean.replace(rem,'').strip()
#     file_match = re.search(r'\b(\w[\w\s\-]*\.\w{2,5})\b',q_clean)
#     if file_match:
#         search_file(file_match.group(1).strip()); return
#     for keyword, ext in FILE_EXT_MAP.items():
#         if keyword in q_clean:
#             speak(r(f"Searching for {keyword} files.",f"{keyword} file dhundh raha hoon."))
#             search_dirs=[os.path.expanduser("~\\Desktop"),os.path.expanduser("~\\Documents"),os.path.expanduser("~\\Downloads"),os.path.expanduser("~")]
#             found=[]
#             for base in search_dirs:
#                 try:
#                     for root,dirs,files in os.walk(base):
#                         dirs[:]=[d for d in dirs if d not in ['$Recycle.Bin','Windows','AppData']]
#                         for f in files:
#                             if f.lower().endswith(ext): found.append(os.path.join(root,f))
#                         if len(found)>=5: break
#                 except: pass
#                 if len(found)>=5: break
#             if found:
#                 speak(r(f"Found {len(found)} {keyword} file. Opening the first one.",f"{len(found)} {keyword} file mili. Pehli wali khol raha hoon.")); os.startfile(found[0])
#             else: speak(r(f"No {keyword} files found.",f"Koi {keyword} file nahi mili PC pe."))
#             return
#     if q_clean: search_file(q_clean)

# def read_clipboard():
#     try:
#         import pyperclip; text=pyperclip.paste()
#         if text and text.strip(): speak(r(f"Clipboard contains: {text[:200]}",f"Clipboard mein hai: {text[:200]}"))
#         else: speak(r("Clipboard is empty.","Clipboard khali hai."))
#     except ImportError: speak("Install pyperclip: pip install pyperclip")
#     except: speak(r("Could not read clipboard.","Clipboard nahi padh paya."))

# HINDI_WORDS={'karo','kya','hai','hain','mujhe','mera','tera','tum','aap','bolo','batao','kholo','chalao','nahi','hoga','hota','bata','abhi','aaj','theek','accha','suno','dekho','jao','ruko','kaise','kaun','kyun','kab','kahan','kitna','wala','wali','wale','matlab','samajh','pata','laga','dena','lena','jana','pehle','baad','saath','baat','kuch','koi','sirf','bahut','thoda','zyada','jaldi','dheere','bura','naya','purana','bada','chota','garam','thanda','khana','paani','ghar','bahar','yaar','dost','bhai','mere','meri','teri','tere','unka','uska','uski','woh','yeh','isko','usse','humko','humara','aur','lekin','toh','phir','agar','mein','par','bhejo','bhej','sandesh','bajao','chalana','rokna','chalu','shuru','kitne','baje','kaisa','humne','tumne','apna','apni','chahiye','milega','dikhao','batana','zaroor','dobara','wapas','yaad','dilana','remind','quiz','roast','battery','mausam','score','cricket','translate','dhundho','file','rakhna','meaning','matlab','iska','uska','banda','chup','sun','silent'}

# def detect_language(text):
#     words=text.lower().split()
#     if not words: return "en"
#     cnt=sum(1 for w in words if w in HINDI_WORDS)
#     return "hi" if (cnt>=2 or (len(words)>0 and cnt/len(words)>=0.40)) else "en"

# def r(en_text,hi_text): return hi_text if STATE["lang"]=="hi" else en_text

# _TEMP_AUDIO=os.path.join(os.path.expanduser("~"),"_jarvis_tts.mp3")
# _el_ok=False; _gtts_ok=False; _edge_ok=False

# def _init_tts():
#     global _el_ok,_gtts_ok,_edge_ok
#     if ELEVENLABS_API_KEY:
#         try: import elevenlabs; _el_ok=True; print("[VOICE]: ElevenLabs ready")
#         except ImportError: print("[VOICE]: pip install elevenlabs")
#     if not _el_ok:
#         try: import gtts,pygame; _gtts_ok=True; print("[VOICE]: gTTS ready")
#         except ImportError: print("[VOICE]: pip install gtts pygame")
#     if not _el_ok and not _gtts_ok:
#         try: import edge_tts,pygame; _edge_ok=True; print("[VOICE]: edge-tts ready")
#         except ImportError: print("[VOICE]: pip install edge-tts pygame")
#     if not _el_ok and not _gtts_ok and not _edge_ok: print("[VOICE]: pyttsx3 fallback")

# _init_tts()

# def _kill_tts():
#     global _tts_process
#     try:
#         if _tts_process and _tts_process.poll() is None: _tts_process.kill(); _tts_process.wait(timeout=1)
#     except: pass
#     _tts_process=None

# def _play_mp3(path):
#     try:
#         import pygame
#         if pygame.mixer.get_init(): pygame.mixer.quit()
#         pygame.mixer.init(frequency=22050,size=-16,channels=2,buffer=512)
#         pygame.mixer.music.load(path); pygame.mixer.music.play()
#         while pygame.mixer.music.get_busy():
#             if STATE["stop_speak"]: pygame.mixer.music.stop(); break
#             pygame.time.wait(50)
#         pygame.mixer.music.unload(); pygame.mixer.quit(); return True
#     except Exception as e: print(f"[PYGAME ERROR]: {e}"); return False

# def _speak_elevenlabs(text):
#     if not _el_ok or not ELEVENLABS_API_KEY: return False
#     try:
#         url=f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
#         headers={"Accept":"audio/mpeg","Content-Type":"application/json","xi-api-key":ELEVENLABS_API_KEY}
#         payload={"text":text,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.5,"similarity_boost":0.75}}
#         resp=requests.post(url,json=payload,headers=headers,timeout=15)
#         if resp.status_code==200:
#             with open(_TEMP_AUDIO,'wb') as f: f.write(resp.content)
#             result=_play_mp3(_TEMP_AUDIO)
#             try: os.remove(_TEMP_AUDIO)
#             except: pass
#             return result
#         print(f"[ELEVENLABS ERROR]: {resp.status_code}"); return False
#     except Exception as e: print(f"[ELEVENLABS ERROR]: {e}"); return False

# def _speak_gtts(text):
#     if not _gtts_ok: return False
#     try:
#         from gtts import gTTS; tts=gTTS(text=text,lang='en',tld='co.in',slow=False); tts.save(_TEMP_AUDIO)
#         result=_play_mp3(_TEMP_AUDIO)
#         try: os.remove(_TEMP_AUDIO)
#         except: pass
#         return result
#     except Exception as e: print(f"[gTTS ERROR]: {e}"); return False

# def _speak_edge(text):
#     if not _edge_ok: return False
#     try:
#         import asyncio,edge_tts
#         async def _gen():
#             c=edge_tts.Communicate(text,"en-IN-PrabhatNeural",rate="+8%"); await c.save(_TEMP_AUDIO)
#         asyncio.run(_gen())
#         result=_play_mp3(_TEMP_AUDIO)
#         try: os.remove(_TEMP_AUDIO)
#         except: pass
#         return result
#     except Exception as e: print(f"[EDGE-TTS ERROR]: {e}"); return False

# def _speak_pyttsx3(text):
#     try:
#         import pyttsx3; eng=pyttsx3.init(); eng.setProperty('rate',155); eng.setProperty('volume',1.0)
#         v=eng.getProperty('voices'); best=None
#         for voice in (v or []):
#             if any(x in voice.name.lower() for x in ['heera','ravi','prabhat','zira','david']): best=voice.id; break
#         if best: eng.setProperty('voice',best)
#         elif v: eng.setProperty('voice',v[0].id)
#         eng.say(text); eng.runAndWait()
#         try: eng.stop()
#         except: pass
#     except Exception as e:
#         print(f"[PYTTSX3 ERROR]: {e}")
#         try:
#             global _tts_process; safe=text.replace("'"," ").replace('"',' ')
#             ps=f"Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate=2; $s.Speak('{safe}');"
#             _tts_process=subprocess.Popen(["powershell","-NoProfile","-Command",ps],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
#             _tts_process.wait()
#         except: pass
#         finally: _tts_process=None

# def speak(text):
#     if not text or not text.strip(): return
#     STATE["stop_speak"]=False; STATE["mode"]="speaking"
#     STATE["text"]=text[:60]+("..." if len(text)>60 else "")
#     print(f"\n[{ASSISTANT_NAME}]: {text}")
#     with _speak_lock:
#         if STATE["stop_speak"]: print("[SYSTEM]: Cancelled.")
#         elif _el_ok and ELEVENLABS_API_KEY: _speak_elevenlabs(text)
#         elif _gtts_ok: _speak_gtts(text)
#         elif _edge_ok: _speak_edge(text)
#         else: _speak_pyttsx3(text)
#     STATE["stop_speak"]=False
#     if STATE["running"]:
#         STATE["mode"]="idle"
#         STATE["text"]="Silent Mode ON - Jarvis chup hai" if STATE["silent_mode"] else "Listening..."

# def stop_speaking(): STATE["stop_speak"]=True; _kill_tts(); print("[SYSTEM]: Stopped")

# def take_command(timeout=5,phrase_limit=8):
#     rec=sr.Recognizer(); rec.energy_threshold=300; rec.dynamic_energy_threshold=True
#     with sr.Microphone() as src:
#         STATE["mode"]="listening"
#         STATE["text"]="Silent Mode ON - Jarvis chup hai" if STATE["silent_mode"] else "Listening..."
#         print("[MIC]: Listening..."); rec.adjust_for_ambient_noise(src,duration=0.2)
#         try: audio=rec.listen(src,timeout=timeout,phrase_time_limit=phrase_limit)
#         except sr.WaitTimeoutError: STATE["mode"]="idle"; return ""
#     try:
#         STATE["mode"]="thinking"; STATE["text"]="Processing..."
#         q=rec.recognize_google(audio,language='en-IN'); print(f"[YOU]: {q}"); STATE["lang"]=detect_language(q.lower()); return q.lower()
#     except: STATE["mode"]="idle"; return ""

# def listen_for_wake_word():
#     rec=sr.Recognizer(); rec.energy_threshold=300; rec.dynamic_energy_threshold=True
#     with sr.Microphone() as src:
#         rec.adjust_for_ambient_noise(src,duration=0.15)
#         try:
#             audio=rec.listen(src,timeout=3,phrase_time_limit=3)
#             t=rec.recognize_google(audio,language='en-IN').lower()
#             return 'hey jarvis' in t or 'jarvis' in t
#         except: return False

# def _stop_listener_thread():
#     rec=sr.Recognizer(); rec.energy_threshold=400; rec.dynamic_energy_threshold=True
#     while STATE["running"]:
#         if STATE["mode"]!="speaking": time.sleep(0.1); continue
#         try:
#             with sr.Microphone() as src:
#                 rec.adjust_for_ambient_noise(src,duration=0.1)
#                 audio=rec.listen(src,timeout=2,phrase_time_limit=2)
#             txt=rec.recognize_google(audio,language='en-IN').lower()
#             if any(w in txt for w in ['stop','ruko','bas','chup','rukja','stop it']): stop_speaking()
#         except: pass

# def wish_me():
#     h=datetime.datetime.now().hour
#     if h<12: speak(f"Good Morning {OWNER_NAME}! Jarvis online.")
#     elif h<18: speak(f"Good Afternoon {OWNER_NAME}! Jarvis online.")
#     else: speak(f"Good Evening {OWNER_NAME}! Jarvis online.")

# chat_history=[]
# SYSTEM_PROMPT=(f"You are {ASSISTANT_NAME}, a smart AI assistant for {OWNER_NAME}. LANGUAGE RULE: If user writes Hindi in Roman script, reply in Hindi Roman script. If English, reply English. Match language exactly. ALWAYS answer every question. Keep replies SHORT: 1-3 sentences. Be friendly, call user {OWNER_NAME} sometimes. You are JARVIS. Be direct, no 'Sure' or 'Of course'.")

# def ask_ai(user_input):
#     key=GEMINI_API_KEY.strip()
#     if not key or key=="YOUR_GEMINI_API_KEY": print("[GEMINI]: No key set."); return None
#     messages=[]
#     for msg in chat_history[-8:]: messages.append({"role":"user" if msg["role"]=="user" else "model","parts":[{"text":msg["content"]}]})
#     messages.append({"role":"user","parts":[{"text":user_input}]})
#     MODELS=["gemini-2.5-flash-lite","gemini-2.5-flash","gemini-2.5-pro","gemini-2.0-flash"]
#     for model_name in MODELS:
#         try:
#             url=f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={key}"
#             payload={"system_instruction":{"parts":[{"text":SYSTEM_PROMPT}]},"contents":messages,"generationConfig":{"temperature":0.85,"maxOutputTokens":250}}
#             resp=requests.post(url,json=payload,timeout=12); data=resp.json()
#             if resp.status_code==200:
#                 reply=data["candidates"][0]["content"]["parts"][0]["text"].strip()
#                 reply=re.sub(r'\*+','',reply).strip(); print(f"[GEMINI]: {model_name}")
#                 chat_history.append({"role":"user","content":user_input}); chat_history.append({"role":"assistant","content":reply})
#                 if len(chat_history)>20: chat_history.pop(0); chat_history.pop(0)
#                 return reply
#             else:
#                 err=data.get('error',{}).get('message','?'); print(f"[GEMINI ERR]: {model_name} - {err[:80]}")
#                 if "quota" in err.lower() or "429" in str(resp.status_code): continue
#         except Exception as e: print(f"[GEMINI SKIP]: {model_name} - {e}")
#     print("[GEMINI]: ALL models failed."); return None

# def get_news(topic=""):
#     lang=STATE["lang"]
#     try:
#         url=(f"https://newsapi.org/v2/everything?q={topic}&sortBy=publishedAt&pageSize=5&language={'hi' if lang=='hi' else 'en'}&apiKey={NEWS_API_KEY}") if topic else (f"https://newsapi.org/v2/top-headlines?country=in&pageSize=5&apiKey={NEWS_API_KEY}")
#         arts=requests.get(url,timeout=5).json().get("articles",[])
#         if not arts: speak(r("No news found.","Koi news nahi mili.")); return
#         speak(r("Here are the latest headlines:","Yeh rahi latest headlines:"))
#         for i,a in enumerate(arts[:4],1):
#             if STATE["stop_speak"]: break
#             speak(f"{i}. {a.get('title','').split(' - ')[0]}"); time.sleep(0.1)
#     except Exception as e: print(f"[NEWS ERROR]: {e}"); speak(r("Could not fetch news.","News nahi aayi."))

# def get_weather(city=DEFAULT_CITY):
#     try:
#         d=requests.get(f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric",timeout=5).json()
#         if d.get("cod")==200: speak(r(f"In {city}: {d['main']['temp']:.0f}C, {d['weather'][0]['description']}. Feels like {d['main']['feels_like']:.0f}C. Humidity {d['main']['humidity']}%.",f"{city} mein {d['main']['temp']:.0f} degree, {d['weather'][0]['description']}. {d['main']['feels_like']:.0f} jaisa lag raha. Humidity {d['main']['humidity']} percent."))
#         else: speak(r(f"Couldn't find weather for {city}.",f"{city} ka mausam nahi mila."))
#     except: speak(r("Weather unavailable.","Mausam service band hai."))

# def get_time(): speak(r(f"It is {datetime.datetime.now().strftime('%I:%M %p')}.",f"Abhi {datetime.datetime.now().strftime('%I:%M %p')} baj rahe hain."))
# def get_date(): speak(r(f"Today is {datetime.datetime.now().strftime('%A, %d %B %Y')}.",f"Aaj {datetime.datetime.now().strftime('%A, %d %B %Y')} hai."))

# GOOGLE_TRIGGERS=['search for','look up','find on google','on google','google pe','google karo','google pe search','dhundho','find']
# def _extract_search_query(q):
#     c=q
#     for t in sorted(GOOGLE_TRIGGERS,key=len,reverse=True): c=c.replace(t,'')
#     return c.strip()

# def search_google(query):
#     c=_extract_search_query(query)
#     if not c: speak(r("What to search?","Kya search karu?")); return
#     speak(r(f"Searching {c} on Google.",f"{c} Google pe search kar raha hoon.")); open_in_chrome(f"https://www.google.com/search?q={c.replace(' ','+')}")

# def search_wikipedia(query):
#     speak(r(f"Looking up {query}.",f"{query} dhundh raha hoon."))
#     try: wikipedia.set_lang("en"); speak(wikipedia.summary(query,sentences=2))
#     except: search_google(query)

# def open_whatsapp():
#     username=os.environ.get("USERNAME","User"); path=rf"C:\Users\{username}\AppData\Local\WhatsApp\WhatsApp.exe"
#     if os.path.exists(path): speak(r("Opening WhatsApp.","WhatsApp khol raha hoon.")); os.startfile(path); return
#     os.system("start whatsapp://"); speak(r("Opening WhatsApp.","WhatsApp khol raha hoon."))

# def send_whatsapp_message(contact,message):
#     contact=contact.strip()
#     if not contact: speak(r("Who should I send the message to?","Kisko bhejun?")); return
#     speak(r(f"Sending message to {contact}.",f"{contact} ko message bhej raha hoon."))
#     try:
#         import pyautogui as pg,pyperclip; pg.FAILSAFE=False
#         username=os.environ.get("USERNAME","User"); wa=rf"C:\Users\{username}\AppData\Local\WhatsApp\WhatsApp.exe"
#         if os.path.exists(wa): subprocess.Popen([wa])
#         else: os.system("start whatsapp://")
#         time.sleep(5)
#         try:
#             import pygetwindow as gw; wins=[w for w in gw.getAllWindows() if 'whatsapp' in w.title.lower()]
#             if wins: wins[0].activate(); time.sleep(1.0)
#         except: pg.hotkey('alt','tab'); time.sleep(0.8)
#         pg.hotkey('ctrl','f'); time.sleep(1.2); pg.hotkey('ctrl','a'); time.sleep(0.1); pyperclip.copy(contact); pg.hotkey('ctrl','v'); time.sleep(2.5); pg.press('down'); time.sleep(0.4); pg.press('enter'); time.sleep(1.5)
#         sw,sh=pg.size(); pg.click(sw//2,int(sh*0.93)); time.sleep(0.5); pyperclip.copy(message); pg.hotkey('ctrl','v'); time.sleep(0.3); pg.press('enter')
#         speak(r(f"Message sent to {contact}!",f"{contact} ko message bhej diya!"))
#     except Exception as e: print(f"[WHATSAPP ERROR]: {e}"); speak(r("Could not send message.","Message nahi gaya."))

# def _parse_whatsapp(q):
#     q2=q.lower().strip()
#     for rem in ['whatsapp mein','whatsapp pe','whatsapp par','whatsapp ko','whatsapp']: q2=q2.replace(rem,'').strip()
#     contact=""; message=""
#     m=re.search(r'(?:send\s+(?:a\s+)?(?:message|msg|text)\s+to|text\s+to|message\s+to)\s+([a-zA-Z][a-zA-Z\s]*?)\s+(?:saying|that)\s+(.+)',q2,re.IGNORECASE)
#     if m: contact=m.group(1).strip(); message=m.group(2).strip()
#     if not contact:
#         m=re.search(r'^(?:message|msg|text)\s+([a-zA-Z][a-zA-Z\s]*?)\s+(?:saying|that|ki)\s+(.+)',q2,re.IGNORECASE)
#         if m: contact=m.group(1).strip(); message=m.group(2).strip()
#     if not contact:
#         m=re.search(r'^([a-zA-Z][a-zA-Z\s]*?)\s+(?:saying|that)\s+(.+)',q2,re.IGNORECASE)
#         if m: contact=m.group(1).strip(); message=m.group(2).strip()
#     if not contact:
#         for sep in [' ko message bhejo ki ',' ko message bhej ki ',' ko msg bhejo ki ',' ko message bhejo ke ',' ko message bhejo ',' ko msg bhejo ',' ko sandesh bhejo ki ',' ko sandesh bhejo ']:
#             if sep in q2:
#                 parts=q2.split(sep,1); contact=parts[0].strip(); message=re.sub(r'^(?:ki|ke|that)\s+','',parts[1].strip()).strip(); break
#     if contact:
#         contact=re.sub(r'^to\s+','',contact,flags=re.IGNORECASE)
#         for junk in ['ko','ki','ke','ka','pe','mein','par','whatsapp','message','msg','bhejo','sandesh','send','a','the','please']:
#             contact=re.sub(rf'^\s*{junk}\s*$','',contact,flags=re.IGNORECASE); contact=re.sub(rf'\s+{junk}\s*$','',contact,flags=re.IGNORECASE)
#         contact=contact.strip()
#     print(f"[WA PARSE]: contact='{contact}' | message='{message}'"); return contact,message

# def handle_whatsapp_command(q):
#     send_trig=['send message','message to','text to','send to','message bhejo','message bhej','ko message','sandesh bhejo','ko msg','msg bhejo','tell ','saying']
#     if not any(t in q for t in send_trig): open_whatsapp(); return
#     contact,message=_parse_whatsapp(q)
#     if not contact or not message:
#         speak(r("Who should I message and what should I say?","Kisko message karu aur kya likhun?"))
#         resp=take_command(timeout=8,phrase_limit=12)
#         if resp:
#             contact,message=_parse_whatsapp(resp)
#             if not contact:
#                 words=resp.strip().split(None,1)
#                 if len(words)==2: contact=words[0]; message=words[1]
#     if not contact or not message: speak(r("Could not understand. Say: send message to Rohit saying hello.","Samajh nahi aaya. Kaho: Rohit ko message bhejo ki hello.")); return
#     speak(r(f"I heard: send message to {contact} saying {message}. Should I send it? Say yes or no.",f"Maine suna: {contact} ko message bhejun - {message}. Kya bhejun? Haan ya na bolo."))
#     confirm=take_command(timeout=6,phrase_limit=3); confirm_low=confirm.lower().strip() if confirm else ""
#     yes_words=['yes','haan','ha','send it','bhejo','ok','okay','correct','sahi','bilkul','sure','do it']
#     no_words=['no','nahi','na','mat bhejo','cancel','ruk','stop','galat','wrong','nope']
#     if any(w in confirm_low for w in yes_words): send_whatsapp_message(contact,message)
#     elif any(w in confirm_low for w in no_words): speak(r("Okay, message cancelled.","Theek hai, message cancel kar diya."))
#     else: speak(r("Could not understand. Message cancelled for safety.","Samajh nahi aaya. Message cancel."))

# def play_on_youtube(song):
#     speak(r(f"Playing {song}.",f"{song} baja raha hoon."))
#     def _play():
#         try:
#             import urllib.parse,urllib.request; q=urllib.parse.quote(song)
#             req=urllib.request.Request(f"https://www.youtube.com/results?search_query={q}",headers={"User-Agent":"Mozilla/5.0 Chrome/120.0.0.0"})
#             with urllib.request.urlopen(req,timeout=8) as resp: content=resp.read().decode('utf-8')
#             vid=re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"',content)
#             url=f"https://www.youtube.com/watch?v={vid[0]}&autoplay=1" if vid else f"https://www.youtube.com/results?search_query={q}"
#             open_in_chrome(url)
#         except: open_in_chrome(f"https://www.youtube.com/results?search_query={song.replace(' ','+')}")
#     threading.Thread(target=_play,daemon=True).start()

# def open_youtube_only(): speak(r("Opening YouTube.","YouTube khol raha hoon.")); open_in_chrome("https://www.youtube.com")

# WEBSITES={'google':'https://www.google.com','youtube':'https://www.youtube.com','facebook':'https://www.facebook.com','instagram':'https://www.instagram.com','twitter':'https://www.twitter.com','github':'https://www.github.com','gmail':'https://mail.google.com','netflix':'https://www.netflix.com','amazon':'https://www.amazon.in','flipkart':'https://www.flipkart.com','stackoverflow':'https://stackoverflow.com','linkedin':'https://www.linkedin.com','reddit':'https://www.reddit.com','spotify':'https://open.spotify.com','maps':'https://maps.google.com','chatgpt':'https://chat.openai.com','cricbuzz':'https://www.cricbuzz.com','hotstar':'https://www.hotstar.com'}
# APPS={'notepad':'notepad.exe','calculator':'calc.exe','paint':'mspaint.exe','word':'winword.exe','excel':'excel.exe','powerpoint':'powerpnt.exe','chrome':'chrome.exe','firefox':'firefox.exe','vlc':'vlc.exe','cmd':'cmd.exe','command prompt':'cmd.exe','task manager':'taskmgr.exe','file explorer':'explorer.exe','control panel':'control.exe','settings':'ms-settings:','vs code':'code','visual studio code':'code'}

# def open_in_chrome(url):
#     username=os.environ.get("USERNAME","User")
#     for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",rf"C:\Users\{username}\AppData\Local\Google\Chrome\Application\chrome.exe"]:
#         if os.path.exists(p): subprocess.Popen([p,url]); return
#     webbrowser.open(url)

# def open_website(name):
#     name=name.strip().lower()
#     if 'whatsapp' in name: open_whatsapp(); return
#     if 'youtube' in name: open_youtube_only(); return
#     for site,url in WEBSITES.items():
#         if site in name: speak(r(f"Opening {site.capitalize()}.",f"{site.capitalize()} khol raha hoon.")); open_in_chrome(url); return
#     speak(r(f"Opening {name}.",f"{name} khol raha hoon.")); open_in_chrome(name if 'http' in name else f"https://www.{name}.com")

# def open_application(name):
#     name=name.strip().lower()
#     if 'whatsapp' in name: open_whatsapp(); return
#     for app,exe in APPS.items():
#         if app in name: speak(r(f"Opening {app.title()}.",f"{app.title()} khol raha hoon.")); os.system(f"start {exe}"); return
#     speak(r(f"Could not find {name}.",f"{name} nahi mila."))

# def system_control(q):
#     if 'shutdown' in q: speak(r("Shutting down!","Shutdown!")); time.sleep(2); os.system("shutdown /s /t 1")
#     elif 'restart' in q: speak(r("Restarting!","Restart!")); time.sleep(2); os.system("shutdown /r /t 1")
#     elif 'sleep' in q: speak(r("Sleep!","Sleep mode!")); os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
#     elif 'lock' in q: speak(r("Locking!","Lock!")); os.system("rundll32.exe user32.dll,LockWorkStation")
#     elif 'volume up' in q or 'increase volume' in q or 'volume badhao' in q:
#         [os.system("nircmd changesysvolume 2000") for _ in range(5)]; speak(r("Volume up!","Volume badha!"))
#     elif 'volume down' in q or 'decrease volume' in q or 'volume kam karo' in q:
#         [os.system("nircmd changesysvolume -2000") for _ in range(5)]; speak(r("Volume down!","Volume ghata!"))
#     elif 'mute' in q: os.system("nircmd mutesysvolume 1"); speak(r("Muted!","Mute!"))
#     elif 'unmute' in q: os.system("nircmd mutesysvolume 0"); speak(r("Unmuted!","Unmute!"))
#     elif 'screenshot' in q:
#         try: import pyautogui; pyautogui.screenshot().save('screenshot.png'); speak(r("Screenshot saved!","Screenshot le liya!"))
#         except: speak("Install pyautogui: pip install pyautogui")

# JOKES=["Why do programmers prefer dark mode? Because light attracts bugs!","A SQL query walks into a bar: Can I JOIN you?","Why did the developer go broke? He used up all his cache!","I told my computer I needed a break - now it sends Kit-Kat ads."]
# FACTS=["Honey never spoils. 3000-year-old Egyptian honey was still edible!","An octopus has three hearts, blue blood, and nine brains!","Python was named after Monty Python, not the snake.","Your brain generates about 23 watts - enough for a small LED!"]

# def tell_joke(): speak(random.choice(JOKES))
# def tell_fact(): speak(random.choice(FACTS))

# def get_smart_reply(q):
#     hi=STATE["lang"]=="hi"
#     if any(w in q for w in ['hello','hi jarvis','hey jarvis']): return "Hey Prateek! Bolo kya kaam hai?" if hi else f"Hey {OWNER_NAME}! What's up?"
#     if any(w in q for w in ['how are you','kaise ho','kaisa hai']): return "Bilkul theek hoon! Sab green hai." if hi else "Running at full power! All systems green."
#     if any(w in q for w in ['your name','who are you','tera naam','kaun ho']): return f"Main {ASSISTANT_NAME} hoon - tumhara personal AI!" if hi else f"I am {ASSISTANT_NAME}, your personal AI!"
#     if any(w in q for w in ['thank','shukriya','thanks']): return "Koi baat nahi!" if hi else "Always happy to help!"
#     if 'i love you' in q: return "Aww! Tum bhi best ho!" if hi else f"You're the best {OWNER_NAME}!"
#     return None

# def conversation_mode():
#     STATE["conv_mode"]=True; STATE["text"]="Conversation Mode ON"
#     speak(r(f"Conversation mode on! Say 'exit chat' to stop.",f"Baat karo {OWNER_NAME}! 'Band karo' bolne pe band ho jaunga."))
#     while STATE["running"] and STATE["conv_mode"]:
#         q=take_command(timeout=8,phrase_limit=15)
#         if not q: continue
#         if any(w in q for w in ['band karo','exit chat','stop chat','bye','bas karo']): STATE["conv_mode"]=False; speak(r("Done!","Theek hai, band!")); return
#         if q.strip() in ['stop','ruko','bas','chup']: stop_speaking(); continue
#         STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."
#         reply=ask_ai(q) or get_smart_reply(q) or r("Try again!","Dobara poocho!"); speak(reply)

# _dictation_mode = False

# def speed_type(text: str):
#     try:
#         import pyautogui as pg, pyperclip
#         pg.FAILSAFE = False
#         time.sleep(0.5)
#         pyperclip.copy(text)
#         pg.hotkey('ctrl', 'v')
#         speak(r(f"Typed: {text[:30]}", f"Type kar diya: {text[:30]}"))
#     except ImportError:
#         speak("Install pyautogui aur pyperclip: pip install pyautogui pyperclip")
#     except Exception as e:
#         print(f"[TYPE ERROR]: {e}"); speak(r("Could not type.", "Type nahi hua."))

# def start_dictation_mode():
#     global _dictation_mode
#     _dictation_mode = True
#     speak(r("Dictation mode on! Say 'stop typing' to stop.",
#             "Dictation shuru! 'Stop typing' bolne pe band ho jayega."))
#     try:
#         import pyautogui as pg, pyperclip; pg.FAILSAFE = False
#         while _dictation_mode and STATE["running"]:
#             q = take_command(timeout=6, phrase_limit=15)
#             if not q: continue
#             if any(w in q for w in ['stop typing','stop dictation','band karo','typing band']):
#                 _dictation_mode = False
#                 speak(r("Dictation stopped.", "Dictation band.")); break
#             q = q.replace('jarvis','').strip()
#             pyperclip.copy(q + ' ')
#             pg.hotkey('ctrl', 'v')
#             time.sleep(0.1)
#     except ImportError:
#         speak("Install pyautogui: pip install pyautogui pyperclip")
#     _dictation_mode = False

# def ai_story_mode():
#     speak(r("Story mode! You start — say the first line of the story.",
#             "Story mode! Tum shuru karo — pehli line bolo."))
#     story_so_far = []
#     turns = 0
#     while STATE["running"] and turns < 10:
#         q = take_command(timeout=12, phrase_limit=20)
#         if not q: continue
#         if any(w in q for w in ['story band','end story','stop story','khatam karo','the end']):
#             if story_so_far:
#                 speak(r("Great story! The end.", "Wah! Mast story. Khatam.")); break
#             break
#         story_so_far.append(f"User: {q}")
#         story_context = "\n".join(story_so_far[-6:])
#         prompt = (f"We are writing a story together. Here is the story so far:\n{story_context}\n\n"
#                   f"Continue the story in 2-3 sentences. Be creative and engaging. "
#                   f"End your part at a point where the user can continue. "
#                   f"Don't add 'Your turn' or similar prompts.")
#         STATE["mode"] = "thinking"; STATE["text"] = "Story likhna..."
#         ai_part = ask_ai(prompt)
#         if ai_part:
#             story_so_far.append(f"Jarvis: {ai_part}")
#             speak(ai_part)
#         else:
#             speak(r("Your turn!", "Tumhari baari!"))
#         turns += 1
#     speak(r("Story over! That was fun.", "Story khatam! Mast tha."))

# GMAIL_ADDRESS  = ""
# GMAIL_APP_PASS = ""

# def read_emails(count: int = 5):
#     if not GMAIL_ADDRESS or not GMAIL_APP_PASS:
#         speak(r("Gmail not configured. Please add your email and App Password in the config.",
#                 "Gmail setup nahi hai. Code mein GMAIL_ADDRESS aur GMAIL_APP_PASS dalo."))
#         return
#     try:
#         import imaplib, email
#         from email.header import decode_header
#         speak(r("Checking your emails...", "Emails check kar raha hoon..."))
#         mail = imaplib.IMAP4_SSL("imap.gmail.com")
#         mail.login(GMAIL_ADDRESS, GMAIL_APP_PASS)
#         mail.select("inbox")
#         _, msgs = mail.search(None, "UNSEEN")
#         ids = msgs[0].split()
#         if not ids:
#             speak(r("No unread emails.", "Koi unread email nahi hai.")); mail.logout(); return
#         speak(r(f"You have {len(ids)} unread emails. Reading latest {min(count,len(ids))}.",
#                 f"Tumhare {len(ids)} unread emails hain. Latest {min(count,len(ids))} padhta hoon."))
#         for uid in ids[-count:][::-1]:
#             if STATE["stop_speak"]: break
#             _, data = mail.fetch(uid, "(RFC822)")
#             msg = email.message_from_bytes(data[0][1])
#             subj_raw, enc = decode_header(msg["Subject"])[0]
#             subject = subj_raw.decode(enc or "utf-8") if isinstance(subj_raw, bytes) else subj_raw
#             sender = msg["From"].split("<")[0].strip().replace('"','')
#             speak(r(f"From {sender}: {subject}", f"{sender} ki taraf se: {subject}"))
#             time.sleep(0.3)
#         mail.logout()
#     except imaplib.IMAP4.error:
#         speak(r("Login failed. Check your App Password.", "Login fail! App Password check karo."))
#     except Exception as e:
#         print(f"[EMAIL ERROR]: {e}")
#         speak(r("Could not read emails.", "Emails nahi padh paya."))

# def send_email(to_addr: str, subject: str, body: str):
#     if not GMAIL_ADDRESS or not GMAIL_APP_PASS:
#         speak(r("Gmail not configured.", "Gmail setup nahi hai.")); return
#     try:
#         import smtplib
#         from email.mime.text import MIMEText
#         from email.mime.multipart import MIMEMultipart
#         msg = MIMEMultipart()
#         msg["From"] = GMAIL_ADDRESS; msg["To"] = to_addr
#         msg["Subject"] = subject; msg.attach(MIMEText(body, "plain"))
#         with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
#             s.login(GMAIL_ADDRESS, GMAIL_APP_PASS)
#             s.sendmail(GMAIL_ADDRESS, to_addr, msg.as_string())
#         speak(r(f"Email sent to {to_addr}!", f"Email bhej diya {to_addr} ko!"))
#     except Exception as e:
#         print(f"[EMAIL SEND ERROR]: {e}")
#         speak(r("Could not send email.", "Email nahi gaya."))

# def handle_email_command(q: str):
#     if any(w in q for w in ['send email','email bhejo','mail bhejo','email karo']):
#         speak(r("Who should I send the email to? Say the email address.",
#                 "Kisko email bhejun? Email address bolo."))
#         to_resp = take_command(timeout=8, phrase_limit=8)
#         if not to_resp: speak(r("No address heard.","Address nahi suna.")); return
#         to_addr = to_resp.replace(' at ', '@').replace(' dot ', '.').replace(' ','').lower()
#         speak(r("What is the subject?", "Subject kya hai?")); time.sleep(0.3)
#         subj = take_command(timeout=8, phrase_limit=10)
#         if not subj: subj = "Message from Jarvis"
#         speak(r("What should I write in the email?", "Email mein kya likhun?")); time.sleep(0.3)
#         body = take_command(timeout=15, phrase_limit=30)
#         if not body: speak(r("No content heard.","Content nahi suna.")); return
#         speak(r(f"Sending email to {to_addr} with subject '{subj}'. Confirm? Say yes or no.",
#                 f"{to_addr} ko email bhejun, subject '{subj}'? Haan ya na?"))
#         conf = take_command(timeout=6, phrase_limit=3)
#         if conf and any(w in conf for w in ['yes','haan','ha','ok','bhejo']):
#             send_email(to_addr, subj, body)
#         else:
#             speak(r("Email cancelled.","Email cancel."))
#         return
#     read_emails()

# SHORTCUTS_FILE = "jarvis_shortcuts.json"

# def load_shortcuts() -> dict:
#     try:
#         if os.path.exists(SHORTCUTS_FILE):
#             with open(SHORTCUTS_FILE,"r",encoding="utf-8") as f: return json.load(f)
#     except: pass
#     return {}

# def save_shortcuts(sc: dict):
#     try:
#         with open(SHORTCUTS_FILE,"w",encoding="utf-8") as f: json.dump(sc,f,indent=2,ensure_ascii=False)
#     except: pass

# SHORTCUTS = load_shortcuts()

# def add_shortcut():
#     speak(r("What should be the shortcut name? Say something short like 'college folder' or 'morning routine'.",
#             "Shortcut ka naam kya ho? Jaise 'college folder' ya 'morning routine'."))
#     name = take_command(timeout=8, phrase_limit=6)
#     if not name: speak(r("No name heard.","Naam nahi suna.")); return
#     name = name.replace('jarvis','').strip()
#     speak(r(f"Got it — '{name}'. Now what should Jarvis do? Say a command like 'open chrome', 'play lo-fi music', or say a file path.",
#             f"Theek hai — '{name}'. Ab Jarvis kya kare? Bolo jaise 'open chrome', 'play lo-fi' ya koi path."))
#     action = take_command(timeout=10, phrase_limit=15)
#     if not action: speak(r("No action heard.","Action nahi suna.")); return
#     action = action.replace('jarvis','').strip()
#     SHORTCUTS[name.lower()] = action
#     save_shortcuts(SHORTCUTS)
#     speak(r(f"Shortcut saved! Now say 'jarvis {name}' anytime.",
#             f"Shortcut save! Ab 'jarvis {name}' bolo kabhi bhi."))

# def list_shortcuts():
#     if not SHORTCUTS:
#         speak(r("No shortcuts saved yet. Say 'jarvis add shortcut' to create one.",
#                 "Abhi koi shortcut nahi hai. 'Jarvis shortcut add karo' bolo.")); return
#     speak(r(f"You have {len(SHORTCUTS)} shortcuts: {', '.join(SHORTCUTS.keys())}",
#             f"Tumhare {len(SHORTCUTS)} shortcuts hain: {', '.join(SHORTCUTS.keys())}"))

# def delete_shortcut(name: str):
#     if name in SHORTCUTS:
#         del SHORTCUTS[name]; save_shortcuts(SHORTCUTS)
#         speak(r(f"Shortcut '{name}' deleted.", f"'{name}' shortcut delete ho gaya."))
#     else:
#         speak(r(f"No shortcut named '{name}'.", f"'{name}' naam ka koi shortcut nahi."))

# def check_and_run_shortcut(q: str) -> bool:
#     q_low = q.lower().strip()
#     for name, action in SHORTCUTS.items():
#         if name in q_low:
#             speak(r(f"Running shortcut: {name}", f"Shortcut chala raha hoon: {name}"))
#             process_command(action)
#             return True
#     return False

# MOOD_PLAYLISTS = {
#     "sad":"sad emotional hindi songs playlist","dukhi":"sad emotional hindi songs playlist",
#     "rone wala":"sad emotional hindi songs playlist","heartbreak":"heartbreak songs hindi playlist",
#     "happy":"happy hindi party songs playlist","khush":"happy bollywood songs 2024",
#     "mast":"mast bollywood songs playlist","excited":"energetic hype songs hindi",
#     "romantic":"romantic hindi love songs playlist","pyaar":"romantic hindi songs playlist",
#     "love":"best romantic songs hindi","chill":"chill lofi hindi songs",
#     "relax":"relaxing hindi songs playlist","shant":"calm peaceful hindi songs",
#     "sona":"sleep music soft songs","neend":"sleep relaxing music hindi",
#     "study":"study music lofi beats concentration","padhna":"lofi study music hindi",
#     "focus":"focus music deep work beats","concentrate":"concentration study music lofi",
#     "workout":"gym workout songs hindi energetic","gym":"gym motivation songs hindi 2024",
#     "energy":"high energy workout songs","dance":"dance party hindi songs playlist",
#     "bhangra":"bhangra punjabi dance songs","angry":"intense powerful songs hindi",
#     "gussa":"rock aggressive songs playlist","morning":"good morning fresh hindi songs",
#     "subah":"morning motivation hindi songs","night":"night drive hindi songs playlist",
#     "raat":"late night hindi songs chill",
# }

# def play_mood_music(q: str):
#     q_low = q.lower()
#     for mood, playlist in MOOD_PLAYLISTS.items():
#         if mood in q_low:
#             speak(r(f"Playing {mood} music for you!", f"Tumhara {mood} mood — perfect music baja raha hoon!"))
#             play_on_youtube(playlist); return
#     speak(r("What's your mood right now? Happy, sad, chill, study, workout, romantic?",
#             "Abhi mood kaisa hai? Happy, sad, chill, study, workout, ya romantic?"))
#     mood_resp = take_command(timeout=8, phrase_limit=5)
#     if mood_resp:
#         for mood, playlist in MOOD_PLAYLISTS.items():
#             if mood in mood_resp.lower():
#                 speak(r(f"{mood.title()} mood! Perfect music incoming.", f"{mood.title()} mood! Bilkul sahi music aata hai."))
#                 play_on_youtube(playlist); return
#     speak(r("Playing some good vibes music!", "Achha music baja raha hoon!"))
#     play_on_youtube("best hindi songs 2024 playlist")

# SILENT_ON_WORDS  = ['jarvis silent','silent mode','chup raho jarvis','chup ho jao','silent on','chup ho','background mein raho','dosto se baat','friends ke saath']
# SILENT_OFF_WORDS = ['jarvis sun','hey jarvis','jarvis wapas','silent off','active ho','active ho jao','wapas aa jao','sun jarvis','jarvis active','ab sun','sun ab']

# def enable_silent_mode():
#     STATE["silent_mode"]=True; STATE["text"]="Silent Mode ON - Jarvis chup hai"
#     print("[SILENT MODE]: ON")
#     speak(r("Okay, going silent. Say 'Hey Jarvis' to wake me up.","Theek hai, main chup hoon. 'Hey Jarvis' bolne pe wapas aaunga."))

# def disable_silent_mode():
#     STATE["silent_mode"]=False; STATE["text"]="Listening..."
#     print("[SILENT MODE]: OFF")
#     speak(r(f"I'm back {OWNER_NAME}! What do you need?",f"Wapas aa gaya {OWNER_NAME}! Kya kaam hai?"))

# SYS_TRIGGERS=['shutdown','restart','sleep','volume up','volume down','increase volume','decrease volume','mute','unmute','screenshot','lock','volume badhao','volume kam karo']

# # ✅ FIX 2: GOODBYE — sys.exit() hataya, STATE reset karke wapas wake word mode mein jao
# GOODBYE_WORDS=['goodbye jarvis','goodbye','bye jarvis','bye','band ho jarvis','deactivate','exit jarvis','stop jarvis','band ho','band kar']

# def is_google_search(q):
#     if q.strip() in ['google','open google','google kholo']: return False
#     if any(t in q for t in ['search for','look up','find on google','google pe search','google pe dhundo','google karo']): return True
#     if re.search(r'\bsearch\b',q): return True
#     if re.search(r'\bgoogle\b.{4,}',q): return True
#     return False

# def process_command(query):
#     q=query.strip().lower()

#     # ✅ FIX 2: Goodbye — ab sys.exit nahi, sirf STATE reset → wake word mode mein wapas
#     if any(q.startswith(w) or q==w for w in GOODBYE_WORDS):
#         speak(f"Goodbye {OWNER_NAME}! Say Hey Jarvis to wake me again.")
#         STATE["conv_mode"] = False
#         STATE["quiz_mode"] = False
#         STATE["silent_mode"] = False
#         STATE["mode"] = "idle"
#         STATE["text"] = "Say  Hey Jarvis  to wake me up"
#         # ← ab program band nahi hoga, wake word mode mein wapas jayega
#         return

#     if any(w in q for w in SILENT_ON_WORDS): enable_silent_mode(); return
#     if any(w in q for w in SILENT_OFF_WORDS):
#         if STATE["silent_mode"]: disable_silent_mode()
#         return

#     if q in ['stop','ruko','bas','chup','rukja','stop reading','stop it','chup raho','shut up']: stop_speaking(); return

#     if any(w in q for w in ['remember','yaad rakhna','note karo','save karo']) or re.search(r'(?:what is my|mera|meri)\s+\w',q): handle_memory_command(q); return
#     if any(w in q for w in ['remind me','reminder','yaad dilana','yaad dila do','set reminder']): set_reminder(q); return
#     if any(w in q for w in ['daily briefing','briefing','morning briefing','aaj ka update']): daily_briefing(); return
#     if any(w in q for w in ['battery','charging','charge kitna','battery kitni','battery status']): get_battery_status(); return
#     if any(w in q for w in ['cricket','cricket score','live score','match score','india score','ipl']): get_cricket_score(); return
#     if any(w in q for w in list(CRYPTO_MAP.keys())+['stock price','share price','crypto price','ka price','bitcoin','ethereum']): handle_price_command(q); return

#     meaning_triggers = ['meaning of','define ','what does','ka matlab','word meaning','matlab kya','matlab batao','ka arth','ka matalab','meaning batao']
#     if any(w in q for w in meaning_triggers):
#         word = None
#         skip = {'of','the','a','an','is','in','what','does','mean','kya','hai','ka','ko','se'}
#         is_hindi_meaning = False
#         m = re.search(r'(\w+)\s+(?:ka matlab|ka arth|ka matalab)', q, re.IGNORECASE)
#         if m and m.group(1).lower() not in skip:
#             word = m.group(1); is_hindi_meaning = True
#         if not word:
#             m = re.search(r'(?:meaning of|define|what does)\s+(?:the\s+|a\s+|an\s+)?(\w+)', q, re.IGNORECASE)
#             if m and m.group(1).lower() not in skip: word = m.group(1)
#         if not word:
#             m = re.search(r'(\w+)\s+(?:meaning|matlab|arth)\s*$', q, re.IGNORECASE)
#             if m and m.group(1).lower() not in skip:
#                 word = m.group(1); is_hindi_meaning = True
#         if word: get_word_meaning(word, force_hindi=is_hindi_meaning); return

#     trans_triggers = ['translate','translation','hindi mein','hindi me','english mein','ko hindi','ko english','in hindi','in english','ka hindi','ka english','hindi matlab','hindi kya','kya hota hai hindi']
#     if any(w in q for w in trans_triggers): handle_translation(q); return
#     if any(w in q for w in ['quiz','gk quiz','quiz shuru','start quiz','quiz mode','quiz karo']): threading.Thread(target=start_quiz,daemon=True).start(); return
#     if any(w in q for w in ['roast me','roast karo','roast mujhe','mujhe roast']): roast_mode(); return

#     if any(w in q for w in ['find file','search file','file dhundho','find my file']):
#         pat=re.search(r'(?:find file|search file|file dhundho|find my file|dhundho file)\s+(.+)',q,re.IGNORECASE)
#         if pat: search_file(pat.group(1).strip())
#         else: speak(r("Which file?","Kaun si file?"))
#         return

#     if any(w in q for w in ['clipboard','copy kya hai','what did i copy']): read_clipboard(); return

#     if any(w in q for w in ['skip ad','ad skip','skip karo']):
#         try:
#             import pyautogui as pg; pg.FAILSAFE=False; sw,sh=pg.size(); pg.click(int(sw*0.84),int(sh*0.84)); time.sleep(0.5); pg.press('end'); speak(r("Done!","Ho gaya!"))
#         except: speak("Install pyautogui.")
#         return

#     if any(w in q for w in ['close all tabs','saare tabs band','tabs close']):
#         try:
#             import pyautogui as pg; pg.FAILSAFE=False; pg.hotkey('ctrl','shift','w'); speak(r("All tabs closed!","Saare tabs band!"))
#         except: pass
#         return

#     if any(w in q for w in ['baat karo','talk to me','chat karo','lets chat']): conversation_mode(); return

#     if 'whatsapp' in q or any(t in q for t in ['send message','message to','text to','message bhejo','ko message','ko msg','saying']):
#         if 'saying' in q and any(t in q for t in ['send','message','text','tell']): handle_whatsapp_command(q); return
#         elif 'whatsapp' in q or any(t in q for t in ['message to','text to','message bhejo','ko message','ko msg']): handle_whatsapp_command(q); return

#     open_trig=['open ','kholo','start karo','chalu karo','launch']
#     if any(q.startswith(t) or (' '+t in q) for t in open_trig) or q.startswith('open '):
#         target=q
#         for t in ['open ','kholo','start karo','chalu karo','launch']: target=target.replace(t,'').strip()
#         if _is_file_command(target):
#             open_file_by_name(target); return

#     play_trig=['play','bajao','chalao','baja do','chala do','play kar do','play karo']
#     wants_play=any(t in q for t in play_trig)
#     wants_yt=('youtube' in q or 'you tube' in q or bool(re.search(r'\byt\b',q)))
#     just_open=q.strip() in ['open youtube','youtube kholo','youtube'] or (wants_yt and not wants_play and len(q.split())<=4)
#     if just_open: open_youtube_only(); return
#     if wants_play or wants_yt:
#         song=q
#         for t in play_trig+['youtube','you tube','on','pe','mein','par']: song=song.replace(t,'')
#         song=re.sub(r'\byt\b','',song).strip()
#         if song: play_on_youtube(song); return
#         else: speak(r("Which song?","Kaun sa gana?")); return

#     if is_google_search(q):
#         c=_extract_search_query(q)
#         if c: search_google(c)
#         else: speak(r("What to search?","Kya search karu?"))
#         return

#     open_trig=['open ','kholo','start karo','chalu karo','launch']
#     if any(q.startswith(t) or (' '+t in q) for t in open_trig) or q.startswith('open '):
#         target=q
#         for t in ['open ','kholo','start karo','chalu karo','launch']: target=target.replace(t,'').strip()
#         if any(a in target for a in APPS): open_application(target); return
#         open_website(target); return

#     if 'wikipedia' in q: search_wikipedia(q.replace('wikipedia','').strip()); return

#     for trig in ['tell me about','explain','who is','who was','what are']:
#         if q.startswith(trig):
#             topic=q.replace(trig,'').strip(); STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."
#             ai_reply=ask_ai(q)
#             if ai_reply: speak(ai_reply)
#             else: search_wikipedia(topic)
#             return

#     if q.startswith('what is') and not any(op in q for op in ['+','-','*','/']):
#         topic=q.replace('what is','').strip()
#         if len(topic.split())<=3: search_wikipedia(topic)
#         else:
#             STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."
#             ai_reply=ask_ai(q)
#             if ai_reply: speak(ai_reply)
#             else: search_wikipedia(topic)
#         return

#     if any(w in q for w in ['news','khabar','headlines']):
#         t=q
#         for w in ['latest news','top news','news about','news on','news','khabar','headlines']: t=t.replace(w,'')
#         get_news(t.strip()); return

#     if any(w in q for w in ['weather','mausam','temperature']):
#         city=q.split('in')[-1].strip() if ' in ' in q else DEFAULT_CITY
#         for w in ['weather','mausam','temperature','ka','mein','of','in']: city=city.replace(w,'').strip()
#         get_weather(city or DEFAULT_CITY); return

#     if any(w in q for w in ['time','baj rahe','kitne baje']): get_time(); return
#     if any(w in q for w in ['date','today','aaj ka','kaunsa din']): get_date(); return
#     if any(w in q for w in SYS_TRIGGERS): system_control(q); return

#     if any(w in q for w in ['calculate','hisab']) or ('what is' in q and any(op in q for op in ['+','-','*','/'])):
#         try:
#             eq=q.replace('calculate','').replace('hisab karo','').replace('what is','').strip()
#             speak(r(f"The answer is {eval(eq)}.",f"Answer hai {eval(eq)}.")); return
#         except: speak(r("Could not calculate.","Calculate nahi hua.")); return

#     if any(w in q for w in ['joke','funny']): tell_joke(); return
#     if any(w in q for w in ['fact','interesting']): tell_fact(); return

#     if any(w in q for w in ['type karo','type kar','likhna shuru','dictation','speed type','auto type']):
#         if any(w in q for w in ['dictation','likhna shuru','dictation mode']):
#             threading.Thread(target=start_dictation_mode, daemon=True).start()
#         else:
#             text = re.sub(r'type karo|type kar|likhna shuru|speed type|auto type','',q).strip()
#             if text: speed_type(text)
#             else:
#                 speak(r("What should I type?","Kya type karun?"))
#                 t = take_command(timeout=8, phrase_limit=15)
#                 if t: speed_type(t.replace('jarvis','').strip())
#         return

#     if any(w in q for w in ['story mode','kahani sunao','story start','story shuru','ek kahani','tell a story','story banao']):
#         threading.Thread(target=ai_story_mode, daemon=True).start(); return

#     if any(w in q for w in ['email','emails','inbox','mail bhejo','email bhejo','email check','email padhna']):
#         handle_email_command(q); return

#     if any(w in q for w in ['shortcut add','add shortcut','naya shortcut','shortcut banao']):
#         add_shortcut(); return
#     if any(w in q for w in ['shortcuts dikhao','list shortcuts','shortcuts kya hain','mere shortcuts']):
#         list_shortcuts(); return
#     if any(w in q for w in ['shortcut delete','shortcut hatao','shortcut remove']):
#         name = re.sub(r'shortcut delete|shortcut hatao|shortcut remove','',q).strip()
#         delete_shortcut(name) if name else speak(r("Which shortcut?","Kaun sa shortcut?")); return

#     mood_words = list(MOOD_PLAYLISTS.keys()) + ['mood music','mood song','mood ke hisaab se','vibe music']
#     if any(w in q for w in mood_words) or ('music' in q and any(w in q for w in ['mood','vibe','feel'])):
#         play_mood_music(q); return

#     if check_and_run_shortcut(q): return

#     reply=get_smart_reply(q)
#     if not reply:
#         STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."; reply=ask_ai(q)
#     if reply: speak(reply)
#     else: speak(r("Let me search that for you.","Google pe dhundh raha hoon.")); search_google(q)

# class JarvisFace:
#     W,H=360,400; BG="#020810"; BLUE="#00c8ff"; CYAN="#00ffff"; GOLD="#ffc300"; DIM="#0a3a4a"; GREEN="#00ff88"

#     def __init__(self,root):
#         self.root=root
#         root.title(f"  {ASSISTANT_NAME} v8.10  |  {OWNER_NAME}")
#         root.geometry(f"{self.W}x{self.H}+60+40")
#         root.configure(bg=self.BG); root.resizable(False,False)
#         root.attributes('-topmost',True)
#         self.cv=tk.Canvas(root,width=self.W,height=self.H,bg=self.BG,highlightthickness=0); self.cv.pack()
#         self._t=0; self._a1=0.0; self._a2=180.0; self._cx=self.W//2; self._cy=self.H//2-20
#         self._build(); self._tick()

#     def _hex_pts(self,cx,cy,r,off=0):
#         return [v for i in range(6) for v in (cx+r*math.cos(math.radians(60*i+off)),cy+r*math.sin(math.radians(60*i+off)))]

#     def _build(self):
#         cx,cy=self._cx,self._cy
#         for row in range(0,self.H+30,30):
#             for col in range(0,self.W+35,35): self.cv.create_polygon(self._hex_pts(col,row,14,0),outline="#071520",fill="",width=1)
#         self.ring_outer=self.cv.create_oval(cx-130,cy-130,cx+130,cy+130,outline=self.DIM,width=1,dash=(4,6))
#         self.ring_mid=self.cv.create_oval(cx-112,cy-112,cx+112,cy+112,outline=self.DIM,width=1)
#         self.arc1=self.cv.create_arc(cx-124,cy-124,cx+124,cy+124,start=0,extent=110,outline=self.BLUE,width=3,style=tk.ARC)
#         self.arc2=self.cv.create_arc(cx-124,cy-124,cx+124,cy+124,start=180,extent=110,outline=self.CYAN,width=2,style=tk.ARC)
#         self.arc3=self.cv.create_arc(cx-100,cy-100,cx+100,cy+100,start=45,extent=70,outline=self.GOLD,width=2,style=tk.ARC)
#         b=118
#         for sx,sy,dx,dy in [(-1,-1,1,0),(-1,-1,0,1),(1,-1,-1,0),(1,-1,0,1),(-1,1,1,0),(-1,1,0,-1),(1,1,-1,0),(1,1,0,-1)]:
#             self.cv.create_line(cx+sx*b,cy+sy*b,cx+sx*b+dx*16,cy+sy*b+dy*16,fill=self.BLUE,width=2)
#         self.face_hex=self.cv.create_polygon(self._hex_pts(cx,cy,86,30),outline=self.BLUE,fill="#030f1e",width=2)
#         self.inner_hex=self.cv.create_polygon(self._hex_pts(cx,cy,92,30),outline=self.DIM,fill="",width=1)
#         self.eli=self.cv.create_rectangle(cx-52,cy-28,cx-10,cy-10,outline=self.CYAN,fill="#002233",width=2)
#         self.el=self.cv.create_rectangle(cx-49,cy-25,cx-13,cy-13,fill=self.CYAN,outline="")
#         self.eri=self.cv.create_rectangle(cx+10,cy-28,cx+52,cy-10,outline=self.CYAN,fill="#002233",width=2)
#         self.er=self.cv.create_rectangle(cx+13,cy-25,cx+49,cy-13,fill=self.CYAN,outline="")
#         self.cv.create_polygon([cx-6,cy-6,cx+6,cy-6,cx+4,cy+9,cx-4,cy+9],fill=self.DIM,outline=self.BLUE,width=1)
#         for i,yo in enumerate([cy+19,cy+25,cy+31,cy+37]): self.cv.create_rectangle(cx-[42,36,28,18][i],yo,cx+[42,36,28,18][i],yo+4,fill=self.DIM,outline="")
#         self.mb=[self.cv.create_rectangle(cx-40+i*11,cy+19,cx-40+i*11+8,cy+38,fill=self.DIM,outline="") for i in range(8)]
#         self.ro=self.cv.create_oval(cx-16,cy+46,cx+16,cy+78,outline=self.BLUE,width=2,fill="#020810")
#         self.rm=self.cv.create_oval(cx-11,cy+51,cx+11,cy+73,outline=self.CYAN,width=1,fill="#011020")
#         self.rc=self.cv.create_oval(cx-6,cy+56,cx+6,cy+68,fill=self.CYAN,outline="")
#         self.cv.create_rectangle(0,0,self.W,28,fill="#020f1c",outline=""); self.cv.create_line(0,28,self.W,28,fill=self.DIM,width=1)
#         self.cv.create_text(self._cx,10,text=f"J.A.R.V.I.S  |  {OWNER_NAME.upper()}  v8.10",fill=self.BLUE,font=("Consolas",9,"bold"))
#         self.cv.create_rectangle(0,self.H-44,self.W,self.H,fill="#020f1c",outline=""); self.cv.create_line(0,self.H-44,self.W,self.H-44,fill=self.DIM,width=1)
#         self.mid=self.cv.create_text(self._cx,self.H-30,text="STANDBY",fill=self.DIM,font=("Consolas",11,"bold"))
#         self.sid=self.cv.create_text(self._cx,self.H-12,text="Bolo: Jarvis [command]",fill=self.DIM,font=("Consolas",8),width=350)

#     def _tick(self):
#         mode=STATE["mode"]; cx,cy=self._cx,self._cy; self._t+=1
#         spd=0.3 if STATE["silent_mode"] else {"idle":0.6,"listening":4,"thinking":6,"speaking":2}.get(mode,0.6)
#         self._a1=(self._a1+spd)%360; self._a2=(self._a2+spd)%360
#         self.cv.itemconfig(self.arc1,start=self._a1); self.cv.itemconfig(self.arc2,start=self._a2); self.cv.itemconfig(self.arc3,start=(self._a2*1.5)%360)
#         ec="#444444" if STATE["silent_mode"] else {"idle":self.CYAN,"listening":self.GREEN,"thinking":self.GOLD,"speaking":self.BLUE}.get(mode,self.CYAN)
#         if STATE["conv_mode"]: ec="#cc88ff"
#         if STATE["quiz_mode"]: ec="#ff8800"
#         if self._t%90<3:
#             self.cv.coords(self.el,cx-49,cy-20,cx-13,cy-18); self.cv.coords(self.er,cx+13,cy-20,cx+49,cy-18)
#         else:
#             self.cv.coords(self.el,cx-49,cy-25,cx-13,cy-13); self.cv.coords(self.er,cx+13,cy-25,cx+49,cy-13)
#         for w in [self.el,self.er]: self.cv.itemconfig(w,fill=ec)
#         for w in [self.eli,self.eri]: self.cv.itemconfig(w,outline=ec)
#         for i,bar in enumerate(self.mb):
#             h=3 if STATE["silent_mode"] else (8+int(16*abs(math.sin(self._t*0.25+i*0.7)))) if mode=="speaking" else (6+int(10*abs(math.sin(self._t*0.15+i*0.5)))) if mode=="listening" else (4+int(6*abs(math.sin(self._t*0.1+i*1.2)))) if mode=="thinking" else 5
#             xp=cx-40+i*11; self.cv.coords(bar,xp,cy+38-h,xp+8,cy+38)
#             bc="#222222" if STATE["silent_mode"] else {"idle":self.DIM,"listening":self.GREEN,"thinking":self.GOLD,"speaking":self.BLUE}.get(mode,self.DIM)
#             if STATE["conv_mode"]: bc="#cc88ff"
#             if STATE["quiz_mode"]: bc="#ff8800"
#             self.cv.itemconfig(bar,fill=bc)
#         pr=6+int(3*abs(math.sin(self._t*0.08))); self.cv.coords(self.rc,cx-pr,cy+62-pr//2,cx+pr,cy+62+pr//2)
#         rc2="#333333" if STATE["silent_mode"] else {"idle":self.CYAN,"listening":self.GREEN,"thinking":self.GOLD,"speaking":"#ffffff"}.get(mode,self.CYAN)
#         if STATE["conv_mode"]: rc2="#cc88ff"
#         self.cv.itemconfig(self.rc,fill=rc2); self.cv.itemconfig(self.rm,outline=rc2)
#         fc="#333333" if STATE["silent_mode"] else {"idle":self.BLUE,"listening":self.GREEN,"thinking":self.GOLD,"speaking":"#8888ff"}.get(mode,self.BLUE)
#         self.cv.itemconfig(self.face_hex,outline=fc); self.cv.itemconfig(self.arc1,outline=fc)
#         lt=" [HI]" if STATE["lang"]=="hi" else " [EN]"
#         if STATE["silent_mode"]:
#             mid_txt="SILENT"; mid_clr="#444444"; side_txt="Chup hoon - 'Hey Jarvis' bolo"; side_clr="#444444"
#         else:
#             lbl={"idle":"STANDBY","listening":"LISTENING","thinking":"THINKING","speaking":"SPEAKING"}
#             clr={"idle":self.DIM,"listening":self.GREEN,"thinking":self.GOLD,"speaking":self.BLUE}
#             pre="CHAT " if STATE["conv_mode"] else "QUIZ " if STATE["quiz_mode"] else ""
#             mid_txt=pre+lbl.get(mode,"STANDBY")+lt; mid_clr=clr.get(mode,self.DIM); side_txt=STATE["text"]; side_clr=clr.get(mode,self.DIM)
#         self.cv.itemconfig(self.mid,text=mid_txt,fill=mid_clr); self.cv.itemconfig(self.sid,text=side_txt,fill=side_clr)
#         if STATE["running"]: self.root.after(40,self._tick)

# # ✅ FIX 1 + FIX 2: ASSISTANT LOOP
# # FIX 1: wish_me() background thread mein → startup 30s → 10s
# # FIX 2: "bye/goodbye" ke baad loop wapas wake word mode mein jata hai
# def assistant_loop():
#     print("="*56)
#     print(f"   JARVIS v8.10  -  {OWNER_NAME.upper()}")
#     print("   FIX 1: Startup fast — wish_me background mein")
#     print("   FIX 2: Bye ke baad dobara Hey Jarvis se active")
#     print("="*56)

#     while STATE["running"]:  # ← ye outer loop hai jo restart allow karta hai

#         # ✅ FIX 1: wish_me background mein chalao — GUI turant show hogi
#         threading.Thread(target=wish_me, daemon=True).start()

#         STATE["mode"]="idle"; STATE["text"]="Say  Hey Jarvis  to wake me up"
#         print("[SYSTEM]: Waiting for wake word 'Hey Jarvis'...")

#         # Wake word sun
#         while STATE["running"]:
#             if listen_for_wake_word(): break
#             time.sleep(0.05)

#         if not STATE["running"]: break

#         speak(f"Hello {OWNER_NAME}! Jarvis active. How can I help you?")
#         STATE["text"]="Listening..."
#         _active = True  # inner loop flag

#         while STATE["running"] and _active:
#             # Silent mode
#             if STATE["silent_mode"]:
#                 try:
#                     rec=sr.Recognizer(); rec.energy_threshold=300
#                     with sr.Microphone() as src:
#                         rec.adjust_for_ambient_noise(src,duration=0.15)
#                         audio=rec.listen(src,timeout=3,phrase_time_limit=4)
#                     heard=rec.recognize_google(audio,language='en-IN').lower()
#                     print(f"[SILENT LISTEN]: {heard}")
#                     if any(w in heard for w in SILENT_OFF_WORDS+['hey jarvis','jarvis']): disable_silent_mode()
#                 except: pass
#                 time.sleep(0.05); continue

#             # Normal listen
#             query=take_command(timeout=6,phrase_limit=10)
#             if not query: STATE["mode"]="idle"; STATE["text"]="Listening..."; continue

#             q_low=query.strip().lower()
#             if q_low in ['stop','ruko','bas','chup raho','shut up']: stop_speaking(); continue

#             if 'jarvis' not in q_low:
#                 print(f"[IGNORED]: {query}")
#                 STATE["mode"]="idle"; STATE["text"]="Listening..."; continue

#             clean_query=q_low.replace('jarvis','').strip()
#             if not clean_query: continue

#             # ✅ FIX 2: Goodbye check — agar goodbye tha toh inner loop band karo
#             is_goodbye = any(clean_query.startswith(w) or clean_query==w
#                              for w in [w.replace('jarvis','').strip() for w in GOODBYE_WORDS])
#             if is_goodbye or any(w in clean_query for w in ['goodbye','bye','band ho','band kar','deactivate','exit','stop jarvis']):
#                 speak(f"Goodbye {OWNER_NAME}! Say Hey Jarvis to wake me again.")
#                 STATE["conv_mode"]=False; STATE["quiz_mode"]=False
#                 STATE["silent_mode"]=False; STATE["mode"]="idle"
#                 STATE["text"]="Say  Hey Jarvis  to wake me up"
#                 _active = False  # inner loop band → outer loop wake word mode mein wapas
#                 break

#             process_command(clean_query)
#             STATE["mode"]="idle"; STATE["text"]="Listening..."; time.sleep(0.1)

# if __name__=="__main__":
#     threading.Thread(target=_stop_listener_thread,daemon=True).start()
#     threading.Thread(target=_battery_watcher,daemon=True).start()
#     threading.Thread(target=assistant_loop,daemon=True).start()
#     root=tk.Tk(); face=JarvisFace(root)
#     root.protocol("WM_DELETE_WINDOW",lambda:(STATE.update({"running":False}),root.destroy()))
#     try: root.mainloop()
#     except: STATE["running"]=False
    




# ============================================================
#   JARVIS AI Assistant v8.10  —  For Prateek
#   NEW IN v8.10:
#     ✅ SPEED TYPE   — "jarvis type karo hello" → cursor pe type
#                       "jarvis dictation mode" → continuous typing
#     ✅ AI STORY     — "jarvis kahani sunao" → turn-by-turn AI story
#     ✅ EMAIL READER — "jarvis emails padhna" → Gmail inbox padhna
#                       "jarvis email bhejo" → voice se email bhejo
#     ✅ SHORTCUTS    — "jarvis shortcut add karo" → apna shortcut banao
#     ✅ MOOD MUSIC   — "jarvis sad music" / "jarvis study music"
#   ──────────────────────────────────────────────────────────
#   ✅ INSTANT START: wikipedia/requests lazy load, TTS background
#   ✅ FIX 2: Band karne ke baad dobara active hoga
# ============================================================

import datetime, webbrowser, os, time
import random, sys, threading, math, re, subprocess, json
import tkinter as tk
import speech_recognition as sr

# ═══════════════════════════════════════════════════════════
# ✅ INSTANT STARTUP FIX — Lazy imports (tab load hoge jab zaroorat ho)
# ═══════════════════════════════════════════════════════════
_requests_mod = None
_wikipedia_mod = None

def _req():
    global _requests_mod
    if _requests_mod is None:
        import requests as _r; _requests_mod = _r
    return _requests_mod

def _wiki():
    global _wikipedia_mod
    if _wikipedia_mod is None:
        import wikipedia as _w; _wikipedia_mod = _w
    return _wikipedia_mod

class _LazyRequests:
    def get(self,*a,**kw):  return _req().get(*a,**kw)
    def post(self,*a,**kw): return _req().post(*a,**kw)

requests = _LazyRequests()
# ═══════════════════════════════════════════════════════════

OWNER_NAME      = "Prateek"
ASSISTANT_NAME  = "Jarvis"
GEMINI_API_KEY  = "AIzaSyAJqLb1ttywPfAI7BYV4umJ0T_YQ7gUO6M"
NEWS_API_KEY    = "6c42d7df40f948589847947109a9106f"
WEATHER_API_KEY = "1ecc55004efec9f3802c0eb666689233"
DEFAULT_CITY    = "Jabalpur"
MEMORY_FILE     = "jarvis_memory.json"
ELEVENLABS_API_KEY  = ""
ELEVENLABS_VOICE_ID = "pNInz6obpgDQGcFmaJgB"

STATE = {
    "mode"        : "idle",
    "text"        : "Say  Hey Jarvis  to wake me up",
    "running"     : True,
    "stop_speak"  : False,
    "conv_mode"   : False,
    "lang"        : "en",
    "quiz_mode"   : False,
    "silent_mode" : False,
}
_tts_process = None
_speak_lock  = threading.Lock()
_tts_ready   = False   # ✅ TTS background mein load hoga

def load_memory():
    try:
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE,"r",encoding="utf-8") as f: return json.load(f)
    except: pass
    return {"preferences":{},"notes":[]}

def save_memory(mem):
    try:
        with open(MEMORY_FILE,"w",encoding="utf-8") as f: json.dump(mem,f,indent=2,ensure_ascii=False)
    except Exception as e: print(f"[MEMORY ERROR]: {e}")

MEMORY = load_memory()

def handle_memory_command(q):
    q_low = q.lower().strip()
    save_kw = ['remember','yaad rakhna','note karo','save karo','note kar','save kar']
    if any(k in q_low for k in save_kw):
        cleaned = q_low
        for k in sorted(save_kw,key=len,reverse=True): cleaned = cleaned.replace(k,'',1).strip()
        cleaned = re.sub(r'^(?:my|mera|meri)\s+','',cleaned).strip()
        m = re.search(r'^(.+?)\s+(?:is|hai|=)\s+(.+)$',cleaned,re.IGNORECASE)
        if m:
            key=m.group(1).strip(); val=m.group(2).strip()
            MEMORY["preferences"][key]=val; save_memory(MEMORY)
            speak(r(f"Got it! Your {key} is {val}.",f"Yaad kar liya! Tumhara {key} hai {val}.")); return
        speak(r("Please say: remember my X is Y","Bolo: remember my X is Y")); return
    recall_kw = ['what is my',"what's my",'mera','meri','tumhara','batao mera']
    if any(k in q_low for k in recall_kw):
        cleaned = q_low
        for k in sorted(recall_kw,key=len,reverse=True): cleaned = cleaned.replace(k,'',1).strip()
        cleaned = re.sub(r'\s*(?:kya hai|hai kya|batao|bata|tell me)\s*$','',cleaned).strip()
        cleaned = re.sub(r'\b(?:favourite|favorite)\b','',cleaned).strip()
        key = cleaned
        val = MEMORY["preferences"].get(key,'')
        if not val:
            for k,v in MEMORY["preferences"].items():
                if key in k or k in key: val=v; key=k; break
        if val: speak(r(f"Your {key} is {val}.",f"Tumhara {key} hai {val}."))
        else:
            all_keys = list(MEMORY["preferences"].keys())
            if all_keys: speak(r(f"I don't have {key} saved. I remember: {', '.join(all_keys)}.",f"{key} save nahi hai. Mujhe yaad hai: {', '.join(all_keys)}."))
            else: speak(r("I haven't saved anything yet.","Abhi kuch save nahi kiya."))
        return
    speak(r("What should I remember? Say: remember my colour is blue","Kya yaad rakhu? Kaho: remember my colour is blue"))

_active_reminders = []

def _fire_reminder(msg): speak(r(f"Reminder {OWNER_NAME}! {msg}",f"Yaad dilana {OWNER_NAME}! {msg}"))

def set_reminder(q):
    min_pat = re.search(r'(\d+)\s*(?:minute|min|minat|minutes?)\s*(?:mein|baad|me|after)?(?:.*?)(?:yaad dilana|remind me|reminder)?\s*(.*)',q,re.IGNORECASE)
    time_pat = re.search(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm|baje)(?:.*?)(?:yaad dilana|remind me)?(?:\s+(?:to|ki|that))?\s*(.*)',q,re.IGNORECASE)
    if min_pat and any(w in q for w in ['minute','min','minat']):
        mins=int(min_pat.group(1)); msg=min_pat.group(2).strip() or "kuch karna tha"
        t=threading.Timer(mins*60,_fire_reminder,args=[msg]); t.daemon=True; t.start(); _active_reminders.append(t)
        speak(r(f"Okay! Reminding you about '{msg}' in {mins} minutes.",f"Theek hai! {mins} minute baad '{msg}' yaad dilaunga.")); return
    if time_pat:
        hr=int(time_pat.group(1)); mn=int(time_pat.group(2) or 0); ap=time_pat.group(3).lower(); msg=(time_pat.group(4) or "kuch karna tha").strip()
        if ap=='pm' and hr!=12: hr+=12
        if ap=='am' and hr==12: hr=0
        now=datetime.datetime.now(); rem=now.replace(hour=hr,minute=mn,second=0,microsecond=0)
        if rem<now: rem+=datetime.timedelta(days=1)
        t=threading.Timer((rem-now).total_seconds(),_fire_reminder,args=[msg]); t.daemon=True; t.start(); _active_reminders.append(t)
        speak(r(f"Reminder set for {hr}:{mn:02d} - {msg}.",f"{hr}:{mn:02d} baje reminder set! - {msg}.")); return
    speak(r("When and what should I remind you about?","Kab aur kisliye yaad dilana hai?"))

def daily_briefing():
    speak(r(f"Good morning {OWNER_NAME}! Here is your daily briefing.",f"Good morning {OWNER_NAME}! Aaj ka briefing sun lo."))
    get_time(); get_date(); time.sleep(0.2); get_weather(DEFAULT_CITY); time.sleep(0.2)
    if not STATE["stop_speak"]: get_news()

def get_battery_status():
    try:
        import psutil; b=psutil.sensors_battery()
        if b is None: speak(r("No battery found.","Battery nahi mili.")); return
        pct=int(b.percent); status=r("charging","charging") if b.power_plugged else r("on battery","battery pe")
        speak(r(f"Battery is at {pct} percent, {status}.",f"Battery {pct} percent hai, {status}."))
    except ImportError: speak("Install psutil: pip install psutil")
    except: speak(r("Could not read battery.","Battery info nahi mili."))

def _battery_watcher():
    try:
        import psutil; alerted=False
        while STATE["running"]:
            b=psutil.sensors_battery()
            if b and not b.power_plugged:
                pct=int(b.percent)
                if pct<=20 and not alerted:
                    speak(r(f"Warning! Battery is at {pct} percent. Please plug in the charger.",f"Warning {OWNER_NAME}! Battery sirf {pct} percent bachi hai. Charger lagao!"))
                    alerted=True
                elif pct>25: alerted=False
            time.sleep(120)
    except: pass

def get_cricket_score():
    try:
        headers={"User-Agent":"Mozilla/5.0"}; resp=requests.get("https://www.cricbuzz.com/cricket-match/live-scores",headers=headers,timeout=6)
        scores=re.findall(r'>([A-Z]{2,4})\s*</span>.*?>([\d/]+)\s*\(',resp.text[:50000])
        if scores:
            result=", ".join([f"{t}: {s}" for t,s in scores[:4]]); speak(r(f"Live cricket scores: {result}",f"Cricket scores: {result}"))
        else: speak(r("Opening Cricbuzz.","Cricbuzz khol raha hoon.")); open_in_chrome("https://www.cricbuzz.com/cricket-match/live-scores")
    except: speak(r("Opening Cricbuzz.","Cricbuzz khol raha hoon.")); open_in_chrome("https://www.cricbuzz.com/cricket-match/live-scores")

CRYPTO_MAP={'bitcoin':'bitcoin','btc':'bitcoin','ethereum':'ethereum','eth':'ethereum','dogecoin':'dogecoin','doge':'dogecoin','solana':'solana','sol':'solana','xrp':'ripple','ripple':'ripple','bnb':'binancecoin'}

def get_crypto_price(coin):
    coin_id=CRYPTO_MAP.get(coin.lower().strip(),coin.lower().replace(' ','-'))
    try:
        data=requests.get(f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=inr,usd",timeout=6).json()
        if coin_id in data:
            inr=data[coin_id].get('inr','N/A'); usd=data[coin_id].get('usd','N/A')
            speak(r(f"{coin.title()} price: {usd} dollars or {inr} rupees.",f"{coin.title()} ka price {usd} dollar ya {inr} rupaye hai."))
        else: speak(r(f"Could not find {coin} price.",f"{coin} ka price nahi mila."))
    except: speak(r("Price service unavailable.","Price nahi mil rahi."))

def get_stock_price(symbol):
    try:
        symbol=symbol.upper().strip(); ns_sym=symbol+".NS" if '.' not in symbol else symbol
        data=requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{ns_sym}?interval=1d&range=1d",headers={"User-Agent":"Mozilla/5.0"},timeout=6).json()
        price=data['chart']['result'][0]['meta']['regularMarketPrice']; curr=data['chart']['result'][0]['meta']['currency']
        speak(r(f"{symbol} stock price is {price:.2f} {curr}.",f"{symbol} ka price hai {price:.2f} {curr}."))
    except: speak(r(f"Opening stock info for {symbol}.",f"{symbol} ka stock browser mein khol raha hoon.")); open_in_chrome(f"https://finance.yahoo.com/quote/{symbol}")

def handle_price_command(q):
    for c in CRYPTO_MAP:
        if c in q: get_crypto_price(c); return
    pat=re.search(r'(?:price of|stock price|share price|ka price|ka stock)\s+([a-zA-Z.]+)',q,re.IGNORECASE)
    if pat: get_stock_price(pat.group(1)); return
    for w in q.split():
        if w.isupper() and len(w)>=2: get_stock_price(w); return
    speak(r("Which stock or crypto?","Kaun sa stock ya crypto check karu?"))

def get_word_meaning(word, force_hindi=False):
    word = word.strip()
    try:
        data = requests.get(f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}", timeout=5).json()
        if isinstance(data, list):
            m       = data[0].get('meanings', [])
            pt      = m[0].get('partOfSpeech', '') if m else ''
            eng_def = m[0].get('definitions', [])[0].get('definition', '') if m else ''
            if STATE["lang"] == "hi" or force_hindi:
                try:
                    import urllib.parse
                    enc      = urllib.parse.quote(eng_def[:200])
                    tr       = requests.get(f"https://api.mymemory.translated.net/get?q={enc}&langpair=en|hi",timeout=6).json()
                    hindi_def = tr.get('responseData', {}).get('translatedText', '').strip()
                    if hindi_def and hindi_def.upper() != "QUERY LENGTH LIMIT EXCEEDED":
                        speak(f"{word} ka matlab hai: {hindi_def}")
                    else:
                        speak(f"{word} ka matlab: {eng_def}")
                except:
                    speak(f"{word} ka matlab: {eng_def}")
            else:
                speak(f"{word}: {pt}. {eng_def}")
            return
        speak(r(f"Could not find meaning of {word}.", f"{word} ka matlab nahi mila."))
    except Exception as e:
        print(f"[MEANING ERROR]: {e}")
        speak(r("Dictionary unavailable.", "Dictionary service band hai."))

LANG_MAP = {'hindi':'hi','english':'en','french':'fr','spanish':'es','german':'de',
            'japanese':'ja','chinese':'zh','arabic':'ar','russian':'ru','urdu':'ur',
            'bengali':'bn','tamil':'ta','telugu':'te','marathi':'mr','gujarati':'gu'}

def translate_text(text, target="hi"):
    try:
        import urllib.parse
        encoded = urllib.parse.quote(text.strip())
        src = "hi" if target == "en" else "en"
        data = requests.get(f"https://api.mymemory.translated.net/get?q={encoded}&langpair={src}|{target}",timeout=8).json()
        t = data.get('responseData', {}).get('translatedText', '').strip()
        if t and t.upper() != "QUERY LENGTH LIMIT EXCEEDED":
            speak(r(f"Translation: {t}", f"Translation: {t}"))
        else:
            speak(r("Could not translate that.", "Translate nahi hua."))
    except:
        speak(r("Translation unavailable.", "Translation service band hai."))

def handle_translation(q):
    q2 = q.strip()
    m = re.search(r'translate\s+(.+?)\s+(?:to|mein|in)\s+(\w+)', q2, re.IGNORECASE)
    if m: translate_text(m.group(1).strip(), LANG_MAP.get(m.group(2).lower(), 'hi')); return
    m = re.search(r'(.+?)\s+ko\s+(?:hindi|english)\s+mein', q2, re.IGNORECASE)
    if m:
        txt = m.group(1).strip(); target = 'en' if 'english' in q2 else 'hi'
        translate_text(txt, target); return
    m = re.search(r'(?:what is\s+)?(.+?)\s+in\s+(hindi|english|french|spanish)', q2, re.IGNORECASE)
    if m: translate_text(m.group(1).strip(), LANG_MAP.get(m.group(2).lower(), 'hi')); return
    m = re.search(r'(.+?)\s+ka\s+(?:hindi|english)\s+(?:mein\s+)?matlab', q2, re.IGNORECASE)
    if m:
        txt = m.group(1).strip(); target = 'en' if 'english' in q2 else 'hi'
        translate_text(txt, target); return
    m = re.search(r'hindi\s+mein\s+(.+?)\s+kya', q2, re.IGNORECASE)
    if m: translate_text(m.group(1).strip(), 'hi'); return
    if 'hindi' in q2:
        txt = re.sub(r'hindi\s*mein|hindi\s*me\s*batao|hindi\s*translate|hindi\s*mein|ko\s*hindi|hindi', '', q2, flags=re.IGNORECASE).strip()
        txt = re.sub(r'\b(kaho|batao|bolo|kya|hai|hota|karo|translate|meaning|matlab)\b', '', txt, flags=re.IGNORECASE).strip()
        if txt: translate_text(txt, 'hi'); return
    if 'english' in q2:
        txt = re.sub(r'english\s*mein|english\s*me\s*batao|english\s*translate|english\s*mein|ko\s*english|english', '', q2, flags=re.IGNORECASE).strip()
        txt = re.sub(r'\b(kaho|batao|bolo|kya|hai|hota|karo|translate|meaning|matlab)\b', '', txt, flags=re.IGNORECASE).strip()
        if txt: translate_text(txt, 'en'); return
    speak(r("Say: translate [word] to hindi", "Bolo: [word] ko hindi mein translate karo"))

GK_QUESTIONS=[("What is the capital of India?","New Delhi"),("Who is known as the Father of the Nation in India?","Mahatma Gandhi"),("What is the largest planet in the solar system?","Jupiter"),("In which year did India gain independence?","1947"),("What is the national animal of India?","Tiger"),("Who invented the telephone?","Alexander Graham Bell"),("What is the chemical symbol for gold?","Au"),("How many states are in India?","28"),("Who wrote India's national anthem?","Rabindranath Tagore"),("What is the smallest planet in the solar system?","Mercury"),("Who was the first person to walk on the moon?","Neil Armstrong"),("What is H2O?","Water"),("In which country was cricket invented?","England"),("What is the speed of light approximately?","300000 kilometers per second"),("Who painted the Mona Lisa?","Leonardo da Vinci")]

def start_quiz():
    STATE["quiz_mode"]=True; STATE["text"]="Quiz Mode ON"
    random.shuffle(GK_QUESTIONS); total=min(5,len(GK_QUESTIONS)); score=0
    speak(r(f"Quiz time {OWNER_NAME}! {total} questions. Ready?",f"Quiz shuru {OWNER_NAME}! {total} sawaal. Taiyar ho?"))
    time.sleep(0.3)
    for i,(question,answer) in enumerate(GK_QUESTIONS[:total],1):
        if not STATE["running"]: break
        speak(r(f"Question {i}: {question}",f"Sawaal {i}: {question}"))
        resp=take_command(timeout=10,phrase_limit=8)
        if not resp: speak(r(f"Time's up! Answer was {answer}.",f"Time khatam! Jawab tha {answer}.")); continue
        correct=set(answer.lower().split())&set(resp.lower().split()) or answer.lower() in resp.lower()
        if correct: score+=1; speak(r("Correct! Well done!",f"Bilkul sahi! Shabash {OWNER_NAME}!"))
        else: speak(r(f"Wrong! Correct answer: {answer}.",f"Galat! Sahi jawab: {answer}."))
        time.sleep(0.2)
    STATE["quiz_mode"]=False; STATE["text"]="Listening..."
    grade="Amazing!" if score==total else "Good job!" if score>=total//2 else "Keep practicing!"
    speak(r(f"Quiz over! Score: {score} out of {total}. {grade}",f"Quiz khatam! Score: {score} mein se {total}. "+("Ekdum mast!" if score==total else "Acha kiya!" if score>=total//2 else "Agle baar better!")))

ROASTS=["Prateek, tum itne slow ho ki even 'loading...' bhi tumse pehle khatam ho jaata hai!","Suno Prateek, tumhara code itna buggy hai ki Stack Overflow bhi nervous ho jaata hai!","Tumhari morning routine dekh ke lagta hai, snooze button tumhara best friend hai!","Prateek, tum WiFi se connected ho lekin brain ka airplane mode on hai kya?","Bhai, tumhara life plan utna clear hai jitna Delhi ki hawa, bilkul unclear!","Gym membership liya tha ya sirf Instagram stories ke liye?","Tumhare jokes itne purane hain ki unpe copyright expire ho chuka hai!"]

def roast_mode():
    speak(r(f"Okay {OWNER_NAME}, you asked for it!",f"Theek hai Prateek, tumne maanga!")); time.sleep(0.3); speak(random.choice(ROASTS))

def search_file(filename):
    speak(r(f"Searching for {filename} on your PC.",f"{filename} dhundh raha hoon PC pe."))
    search_dirs=[os.path.expanduser("~\\Desktop"),os.path.expanduser("~\\Documents"),os.path.expanduser("~\\Downloads"),os.path.expanduser("~\\Pictures"),os.path.expanduser("~")]
    found=[]; fn_lo=filename.lower()
    for base in search_dirs:
        try:
            for root,dirs,files in os.walk(base):
                dirs[:]=[d for d in dirs if d not in ['$Recycle.Bin','Windows','AppData']]
                for f in files:
                    if fn_lo in f.lower(): found.append(os.path.join(root,f))
                if len(found)>=5: break
        except: pass
        if len(found)>=5: break
    if found:
        speak(r(f"Found {len(found)} file. Opening the first one.",f"{len(found)} file mili. Pehli wali khol raha hoon.")); os.startfile(found[0])
    else: speak(r(f"Could not find {filename}.",f"{filename} nahi mila PC pe."))

FILE_EXT_MAP = {
    'python':'.py','py':'.py','text':'.txt','txt':'.txt','pdf':'.pdf',
    'word':'.docx','doc':'.docx','excel':'.xlsx','sheet':'.xlsx',
    'image':'.jpg','photo':'.jpg','picture':'.jpg','video':'.mp4',
    'audio':'.mp3','music':'.mp3','html':'.html','webpage':'.html',
    'css':'.css','java':'.java','cpp':'.cpp','json':'.json',
    'zip':'.zip','powerpoint':'.pptx','presentation':'.pptx',
}

def _is_file_command(q):
    if re.search(r'\b\w+\.\w{2,5}\b', q): return True
    for k in FILE_EXT_MAP:
        if k in q.split(): return True
        if f'{k} file' in q: return True
    return False

def open_file_by_name(q):
    q_clean = q.lower().strip()
    for rem in ['open ','kholo ','launch ','start karo ','chalu karo ']: q_clean=q_clean.replace(rem,'').strip()
    file_match = re.search(r'\b(\w[\w\s\-]*\.\w{2,5})\b',q_clean)
    if file_match: search_file(file_match.group(1).strip()); return
    for keyword, ext in FILE_EXT_MAP.items():
        if keyword in q_clean:
            speak(r(f"Searching for {keyword} files.",f"{keyword} file dhundh raha hoon."))
            search_dirs=[os.path.expanduser("~\\Desktop"),os.path.expanduser("~\\Documents"),os.path.expanduser("~\\Downloads"),os.path.expanduser("~")]
            found=[]
            for base in search_dirs:
                try:
                    for root,dirs,files in os.walk(base):
                        dirs[:]=[d for d in dirs if d not in ['$Recycle.Bin','Windows','AppData']]
                        for f in files:
                            if f.lower().endswith(ext): found.append(os.path.join(root,f))
                        if len(found)>=5: break
                except: pass
                if len(found)>=5: break
            if found:
                speak(r(f"Found {len(found)} {keyword} file. Opening the first one.",f"{len(found)} {keyword} file mili. Pehli wali khol raha hoon.")); os.startfile(found[0])
            else: speak(r(f"No {keyword} files found.",f"Koi {keyword} file nahi mili PC pe."))
            return
    if q_clean: search_file(q_clean)

def read_clipboard():
    try:
        import pyperclip; text=pyperclip.paste()
        if text and text.strip(): speak(r(f"Clipboard contains: {text[:200]}",f"Clipboard mein hai: {text[:200]}"))
        else: speak(r("Clipboard is empty.","Clipboard khali hai."))
    except ImportError: speak("Install pyperclip: pip install pyperclip")
    except: speak(r("Could not read clipboard.","Clipboard nahi padh paya."))

HINDI_WORDS={'karo','kya','hai','hain','mujhe','mera','tera','tum','aap','bolo','batao','kholo','chalao','nahi','hoga','hota','bata','abhi','aaj','theek','accha','suno','dekho','jao','ruko','kaise','kaun','kyun','kab','kahan','kitna','wala','wali','wale','matlab','samajh','pata','laga','dena','lena','jana','pehle','baad','saath','baat','kuch','koi','sirf','bahut','thoda','zyada','jaldi','dheere','bura','naya','purana','bada','chota','garam','thanda','khana','paani','ghar','bahar','yaar','dost','bhai','mere','meri','teri','tere','unka','uska','uski','woh','yeh','isko','usse','humko','humara','aur','lekin','toh','phir','agar','mein','par','bhejo','bhej','sandesh','bajao','chalana','rokna','chalu','shuru','kitne','baje','kaisa','humne','tumne','apna','apni','chahiye','milega','dikhao','batana','zaroor','dobara','wapas','yaad','dilana','remind','quiz','roast','battery','mausam','score','cricket','translate','dhundho','file','rakhna','meaning','matlab','iska','uska','banda','chup','sun','silent'}

def detect_language(text):
    words=text.lower().split()
    if not words: return "en"
    cnt=sum(1 for w in words if w in HINDI_WORDS)
    return "hi" if (cnt>=2 or (len(words)>0 and cnt/len(words)>=0.40)) else "en"

def r(en_text,hi_text): return hi_text if STATE["lang"]=="hi" else en_text

_TEMP_AUDIO=os.path.join(os.path.expanduser("~"),"_jarvis_tts.mp3")
_el_ok=False; _gtts_ok=False; _edge_ok=False

# ✅ INSTANT STARTUP FIX: TTS background thread mein init hoga — GUI block nahi hogi
def _init_tts():
    global _el_ok,_gtts_ok,_edge_ok,_tts_ready
    if ELEVENLABS_API_KEY:
        try: import elevenlabs; _el_ok=True; print("[VOICE]: ElevenLabs ready")
        except ImportError: print("[VOICE]: pip install elevenlabs")
    if not _el_ok:
        try: import gtts,pygame; _gtts_ok=True; print("[VOICE]: gTTS ready")
        except ImportError: print("[VOICE]: pip install gtts pygame")
    if not _el_ok and not _gtts_ok:
        try: import edge_tts,pygame; _edge_ok=True; print("[VOICE]: edge-tts ready")
        except ImportError: print("[VOICE]: pip install edge-tts pygame")
    if not _el_ok and not _gtts_ok and not _edge_ok: print("[VOICE]: pyttsx3 fallback")
    _tts_ready = True
    print("[SYSTEM]: TTS ready!")

threading.Thread(target=_init_tts, daemon=True).start()   # ✅ background mein!

def _kill_tts():
    global _tts_process
    try:
        if _tts_process and _tts_process.poll() is None: _tts_process.kill(); _tts_process.wait(timeout=1)
    except: pass
    _tts_process=None

def _play_mp3(path):
    try:
        import pygame
        if pygame.mixer.get_init(): pygame.mixer.quit()
        pygame.mixer.init(frequency=22050,size=-16,channels=2,buffer=512)
        pygame.mixer.music.load(path); pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            if STATE["stop_speak"]: pygame.mixer.music.stop(); break
            pygame.time.wait(50)
        pygame.mixer.music.unload(); pygame.mixer.quit(); return True
    except Exception as e: print(f"[PYGAME ERROR]: {e}"); return False

def _speak_elevenlabs(text):
    if not _el_ok or not ELEVENLABS_API_KEY: return False
    try:
        url=f"https://api.elevenlabs.io/v1/text-to-speech/{ELEVENLABS_VOICE_ID}"
        headers={"Accept":"audio/mpeg","Content-Type":"application/json","xi-api-key":ELEVENLABS_API_KEY}
        payload={"text":text,"model_id":"eleven_multilingual_v2","voice_settings":{"stability":0.5,"similarity_boost":0.75}}
        resp=requests.post(url,json=payload,headers=headers,timeout=15)
        if resp.status_code==200:
            with open(_TEMP_AUDIO,'wb') as f: f.write(resp.content)
            result=_play_mp3(_TEMP_AUDIO)
            try: os.remove(_TEMP_AUDIO)
            except: pass
            return result
        print(f"[ELEVENLABS ERROR]: {resp.status_code}"); return False
    except Exception as e: print(f"[ELEVENLABS ERROR]: {e}"); return False

def _speak_gtts(text):
    if not _gtts_ok: return False
    try:
        from gtts import gTTS; tts=gTTS(text=text,lang='en',tld='co.in',slow=False); tts.save(_TEMP_AUDIO)
        result=_play_mp3(_TEMP_AUDIO)
        try: os.remove(_TEMP_AUDIO)
        except: pass
        return result
    except Exception as e: print(f"[gTTS ERROR]: {e}"); return False

def _speak_edge(text):
    if not _edge_ok: return False
    try:
        import asyncio,edge_tts
        async def _gen():
            c=edge_tts.Communicate(text,"en-IN-PrabhatNeural",rate="+8%"); await c.save(_TEMP_AUDIO)
        asyncio.run(_gen())
        result=_play_mp3(_TEMP_AUDIO)
        try: os.remove(_TEMP_AUDIO)
        except: pass
        return result
    except Exception as e: print(f"[EDGE-TTS ERROR]: {e}"); return False

def _speak_pyttsx3(text):
    try:
        import pyttsx3; eng=pyttsx3.init(); eng.setProperty('rate',155); eng.setProperty('volume',1.0)
        v=eng.getProperty('voices'); best=None
        for voice in (v or []):
            if any(x in voice.name.lower() for x in ['heera','ravi','prabhat','zira','david']): best=voice.id; break
        if best: eng.setProperty('voice',best)
        elif v: eng.setProperty('voice',v[0].id)
        eng.say(text); eng.runAndWait()
        try: eng.stop()
        except: pass
    except Exception as e:
        print(f"[PYTTSX3 ERROR]: {e}")
        try:
            global _tts_process; safe=text.replace("'"," ").replace('"',' ')
            ps=f"Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.Rate=2; $s.Speak('{safe}');"
            _tts_process=subprocess.Popen(["powershell","-NoProfile","-Command",ps],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            _tts_process.wait()
        except: pass
        finally: _tts_process=None

def speak(text):
    if not text or not text.strip(): return
    # ✅ TTS ready hone ka wait (max 10 sec) — background mein load ho raha hai
    t0 = time.time()
    while not _tts_ready and (time.time()-t0) < 10:
        time.sleep(0.1)
    STATE["stop_speak"]=False; STATE["mode"]="speaking"
    STATE["text"]=text[:60]+("..." if len(text)>60 else "")
    print(f"\n[{ASSISTANT_NAME}]: {text}")
    with _speak_lock:
        if STATE["stop_speak"]: print("[SYSTEM]: Cancelled.")
        elif _el_ok and ELEVENLABS_API_KEY: _speak_elevenlabs(text)
        elif _gtts_ok: _speak_gtts(text)
        elif _edge_ok: _speak_edge(text)
        else: _speak_pyttsx3(text)
    STATE["stop_speak"]=False
    if STATE["running"]:
        STATE["mode"]="idle"
        STATE["text"]="Silent Mode ON - Jarvis chup hai" if STATE["silent_mode"] else "Listening..."

def stop_speaking(): STATE["stop_speak"]=True; _kill_tts(); print("[SYSTEM]: Stopped")

def take_command(timeout=5,phrase_limit=8):
    rec=sr.Recognizer(); rec.energy_threshold=300; rec.dynamic_energy_threshold=True
    with sr.Microphone() as src:
        STATE["mode"]="listening"
        STATE["text"]="Silent Mode ON - Jarvis chup hai" if STATE["silent_mode"] else "Listening..."
        print("[MIC]: Listening..."); rec.adjust_for_ambient_noise(src,duration=0.2)
        try: audio=rec.listen(src,timeout=timeout,phrase_time_limit=phrase_limit)
        except sr.WaitTimeoutError: STATE["mode"]="idle"; return ""
    try:
        STATE["mode"]="thinking"; STATE["text"]="Processing..."
        q=rec.recognize_google(audio,language='en-IN'); print(f"[YOU]: {q}"); STATE["lang"]=detect_language(q.lower()); return q.lower()
    except: STATE["mode"]="idle"; return ""

def listen_for_wake_word():
    rec=sr.Recognizer(); rec.energy_threshold=300; rec.dynamic_energy_threshold=True
    with sr.Microphone() as src:
        rec.adjust_for_ambient_noise(src,duration=0.15)
        try:
            audio=rec.listen(src,timeout=3,phrase_time_limit=3)
            t=rec.recognize_google(audio,language='en-IN').lower()
            return 'hey jarvis' in t or 'jarvis' in t
        except: return False

def _stop_listener_thread():
    rec=sr.Recognizer(); rec.energy_threshold=400; rec.dynamic_energy_threshold=True
    while STATE["running"]:
        if STATE["mode"]!="speaking": time.sleep(0.1); continue
        try:
            with sr.Microphone() as src:
                rec.adjust_for_ambient_noise(src,duration=0.1)
                audio=rec.listen(src,timeout=2,phrase_time_limit=2)
            txt=rec.recognize_google(audio,language='en-IN').lower()
            if any(w in txt for w in ['stop','ruko','bas','chup','rukja','stop it']): stop_speaking()
        except: pass

def wish_me():
    h=datetime.datetime.now().hour
    if h<12: speak(f"Good Morning {OWNER_NAME}! Jarvis online.")
    elif h<18: speak(f"Good Afternoon {OWNER_NAME}! Jarvis online.")
    else: speak(f"Good Evening {OWNER_NAME}! Jarvis online.")

chat_history=[]
SYSTEM_PROMPT=(f"You are {ASSISTANT_NAME}, a smart AI assistant for {OWNER_NAME}. LANGUAGE RULE: If user writes Hindi in Roman script, reply in Hindi Roman script. If English, reply English. Match language exactly. ALWAYS answer every question. Keep replies SHORT: 1-3 sentences. Be friendly, call user {OWNER_NAME} sometimes. You are JARVIS. Be direct, no 'Sure' or 'Of course'.")

def ask_ai(user_input):
    key=GEMINI_API_KEY.strip()
    if not key or key=="YOUR_GEMINI_API_KEY": print("[GEMINI]: No key set."); return None
    messages=[]
    for msg in chat_history[-8:]: messages.append({"role":"user" if msg["role"]=="user" else "model","parts":[{"text":msg["content"]}]})
    messages.append({"role":"user","parts":[{"text":user_input}]})
    MODELS=["gemini-2.5-flash-lite","gemini-2.5-flash","gemini-2.5-pro","gemini-2.0-flash"]
    for model_name in MODELS:
        try:
            url=f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={key}"
            payload={"system_instruction":{"parts":[{"text":SYSTEM_PROMPT}]},"contents":messages,"generationConfig":{"temperature":0.85,"maxOutputTokens":250}}
            resp=requests.post(url,json=payload,timeout=12); data=resp.json()
            if resp.status_code==200:
                reply=data["candidates"][0]["content"]["parts"][0]["text"].strip()
                reply=re.sub(r'\*+','',reply).strip(); print(f"[GEMINI]: {model_name}")
                chat_history.append({"role":"user","content":user_input}); chat_history.append({"role":"assistant","content":reply})
                if len(chat_history)>20: chat_history.pop(0); chat_history.pop(0)
                return reply
            else:
                err=data.get('error',{}).get('message','?'); print(f"[GEMINI ERR]: {model_name} - {err[:80]}")
                if "quota" in err.lower() or "429" in str(resp.status_code): continue
        except Exception as e: print(f"[GEMINI SKIP]: {model_name} - {e}")
    print("[GEMINI]: ALL models failed."); return None

def get_news(topic=""):
    lang=STATE["lang"]
    try:
        url=(f"https://newsapi.org/v2/everything?q={topic}&sortBy=publishedAt&pageSize=5&language={'hi' if lang=='hi' else 'en'}&apiKey={NEWS_API_KEY}") if topic else (f"https://newsapi.org/v2/top-headlines?country=in&pageSize=5&apiKey={NEWS_API_KEY}")
        arts=requests.get(url,timeout=5).json().get("articles",[])
        if not arts: speak(r("No news found.","Koi news nahi mili.")); return
        speak(r("Here are the latest headlines:","Yeh rahi latest headlines:"))
        for i,a in enumerate(arts[:4],1):
            if STATE["stop_speak"]: break
            speak(f"{i}. {a.get('title','').split(' - ')[0]}"); time.sleep(0.1)
    except Exception as e: print(f"[NEWS ERROR]: {e}"); speak(r("Could not fetch news.","News nahi aayi."))

def get_weather(city=DEFAULT_CITY):
    try:
        d=requests.get(f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric",timeout=5).json()
        if d.get("cod")==200: speak(r(f"In {city}: {d['main']['temp']:.0f}C, {d['weather'][0]['description']}. Feels like {d['main']['feels_like']:.0f}C. Humidity {d['main']['humidity']}%.",f"{city} mein {d['main']['temp']:.0f} degree, {d['weather'][0]['description']}. {d['main']['feels_like']:.0f} jaisa lag raha. Humidity {d['main']['humidity']} percent."))
        else: speak(r(f"Couldn't find weather for {city}.",f"{city} ka mausam nahi mila."))
    except: speak(r("Weather unavailable.","Mausam service band hai."))

def get_time(): speak(r(f"It is {datetime.datetime.now().strftime('%I:%M %p')}.",f"Abhi {datetime.datetime.now().strftime('%I:%M %p')} baj rahe hain."))
def get_date(): speak(r(f"Today is {datetime.datetime.now().strftime('%A, %d %B %Y')}.",f"Aaj {datetime.datetime.now().strftime('%A, %d %B %Y')} hai."))

GOOGLE_TRIGGERS=['search for','look up','find on google','on google','google pe','google karo','google pe search','dhundho','find']
def _extract_search_query(q):
    c=q
    for t in sorted(GOOGLE_TRIGGERS,key=len,reverse=True): c=c.replace(t,'')
    return c.strip()

def search_google(query):
    c=_extract_search_query(query)
    if not c: speak(r("What to search?","Kya search karu?")); return
    speak(r(f"Searching {c} on Google.",f"{c} Google pe search kar raha hoon.")); open_in_chrome(f"https://www.google.com/search?q={c.replace(' ','+')}")

def search_wikipedia(query):
    speak(r(f"Looking up {query}.",f"{query} dhundh raha hoon."))
    try: _wiki().set_lang("en"); speak(_wiki().summary(query,sentences=2))
    except: search_google(query)

def open_whatsapp():
    username=os.environ.get("USERNAME","User"); path=rf"C:\Users\{username}\AppData\Local\WhatsApp\WhatsApp.exe"
    if os.path.exists(path): speak(r("Opening WhatsApp.","WhatsApp khol raha hoon.")); os.startfile(path); return
    os.system("start whatsapp://"); speak(r("Opening WhatsApp.","WhatsApp khol raha hoon."))

def send_whatsapp_message(contact,message):
    contact=contact.strip()
    if not contact: speak(r("Who should I send the message to?","Kisko bhejun?")); return
    speak(r(f"Sending message to {contact}.",f"{contact} ko message bhej raha hoon."))
    try:
        import pyautogui as pg,pyperclip; pg.FAILSAFE=False
        username=os.environ.get("USERNAME","User"); wa=rf"C:\Users\{username}\AppData\Local\WhatsApp\WhatsApp.exe"
        if os.path.exists(wa): subprocess.Popen([wa])
        else: os.system("start whatsapp://")
        time.sleep(5)
        try:
            import pygetwindow as gw; wins=[w for w in gw.getAllWindows() if 'whatsapp' in w.title.lower()]
            if wins: wins[0].activate(); time.sleep(1.0)
        except: pg.hotkey('alt','tab'); time.sleep(0.8)
        pg.hotkey('ctrl','f'); time.sleep(1.2); pg.hotkey('ctrl','a'); time.sleep(0.1); pyperclip.copy(contact); pg.hotkey('ctrl','v'); time.sleep(2.5); pg.press('down'); time.sleep(0.4); pg.press('enter'); time.sleep(1.5)
        sw,sh=pg.size(); pg.click(sw//2,int(sh*0.93)); time.sleep(0.5); pyperclip.copy(message); pg.hotkey('ctrl','v'); time.sleep(0.3); pg.press('enter')
        speak(r(f"Message sent to {contact}!",f"{contact} ko message bhej diya!"))
    except Exception as e: print(f"[WHATSAPP ERROR]: {e}"); speak(r("Could not send message.","Message nahi gaya."))

def _parse_whatsapp(q):
    q2=q.lower().strip()
    for rem in ['whatsapp mein','whatsapp pe','whatsapp par','whatsapp ko','whatsapp']: q2=q2.replace(rem,'').strip()
    contact=""; message=""
    m=re.search(r'(?:send\s+(?:a\s+)?(?:message|msg|text)\s+to|text\s+to|message\s+to)\s+([a-zA-Z][a-zA-Z\s]*?)\s+(?:saying|that)\s+(.+)',q2,re.IGNORECASE)
    if m: contact=m.group(1).strip(); message=m.group(2).strip()
    if not contact:
        m=re.search(r'^(?:message|msg|text)\s+([a-zA-Z][a-zA-Z\s]*?)\s+(?:saying|that|ki)\s+(.+)',q2,re.IGNORECASE)
        if m: contact=m.group(1).strip(); message=m.group(2).strip()
    if not contact:
        m=re.search(r'^([a-zA-Z][a-zA-Z\s]*?)\s+(?:saying|that)\s+(.+)',q2,re.IGNORECASE)
        if m: contact=m.group(1).strip(); message=m.group(2).strip()
    if not contact:
        for sep in [' ko message bhejo ki ',' ko message bhej ki ',' ko msg bhejo ki ',' ko message bhejo ke ',' ko message bhejo ',' ko msg bhejo ',' ko sandesh bhejo ki ',' ko sandesh bhejo ']:
            if sep in q2:
                parts=q2.split(sep,1); contact=parts[0].strip(); message=re.sub(r'^(?:ki|ke|that)\s+','',parts[1].strip()).strip(); break
    if contact:
        contact=re.sub(r'^to\s+','',contact,flags=re.IGNORECASE)
        for junk in ['ko','ki','ke','ka','pe','mein','par','whatsapp','message','msg','bhejo','sandesh','send','a','the','please']:
            contact=re.sub(rf'^\s*{junk}\s*$','',contact,flags=re.IGNORECASE); contact=re.sub(rf'\s+{junk}\s*$','',contact,flags=re.IGNORECASE)
        contact=contact.strip()
    print(f"[WA PARSE]: contact='{contact}' | message='{message}'"); return contact,message

def handle_whatsapp_command(q):
    send_trig=['send message','message to','text to','send to','message bhejo','message bhej','ko message','sandesh bhejo','ko msg','msg bhejo','tell ','saying']
    if not any(t in q for t in send_trig): open_whatsapp(); return
    contact,message=_parse_whatsapp(q)
    if not contact or not message:
        speak(r("Who should I message and what should I say?","Kisko message karu aur kya likhun?"))
        resp=take_command(timeout=8,phrase_limit=12)
        if resp:
            contact,message=_parse_whatsapp(resp)
            if not contact:
                words=resp.strip().split(None,1)
                if len(words)==2: contact=words[0]; message=words[1]
    if not contact or not message: speak(r("Could not understand. Say: send message to Rohit saying hello.","Samajh nahi aaya. Kaho: Rohit ko message bhejo ki hello.")); return
    speak(r(f"I heard: send message to {contact} saying {message}. Should I send it? Say yes or no.",f"Maine suna: {contact} ko message bhejun - {message}. Kya bhejun? Haan ya na bolo."))
    confirm=take_command(timeout=6,phrase_limit=3); confirm_low=confirm.lower().strip() if confirm else ""
    yes_words=['yes','haan','ha','send it','bhejo','ok','okay','correct','sahi','bilkul','sure','do it']
    no_words=['no','nahi','na','mat bhejo','cancel','ruk','stop','galat','wrong','nope']
    if any(w in confirm_low for w in yes_words): send_whatsapp_message(contact,message)
    elif any(w in confirm_low for w in no_words): speak(r("Okay, message cancelled.","Theek hai, message cancel kar diya."))
    else: speak(r("Could not understand. Message cancelled for safety.","Samajh nahi aaya. Message cancel."))

def play_on_youtube(song):
    speak(r(f"Playing {song}.",f"{song} baja raha hoon."))
    def _play():
        try:
            import urllib.parse,urllib.request; q=urllib.parse.quote(song)
            req=urllib.request.Request(f"https://www.youtube.com/results?search_query={q}",headers={"User-Agent":"Mozilla/5.0 Chrome/120.0.0.0"})
            with urllib.request.urlopen(req,timeout=8) as resp: content=resp.read().decode('utf-8')
            vid=re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"',content)
            url=f"https://www.youtube.com/watch?v={vid[0]}&autoplay=1" if vid else f"https://www.youtube.com/results?search_query={q}"
            open_in_chrome(url)
        except: open_in_chrome(f"https://www.youtube.com/results?search_query={song.replace(' ','+')}")
    threading.Thread(target=_play,daemon=True).start()

def open_youtube_only(): speak(r("Opening YouTube.","YouTube khol raha hoon.")); open_in_chrome("https://www.youtube.com")

WEBSITES={'google':'https://www.google.com','youtube':'https://www.youtube.com','facebook':'https://www.facebook.com','instagram':'https://www.instagram.com','twitter':'https://www.twitter.com','github':'https://www.github.com','gmail':'https://mail.google.com','netflix':'https://www.netflix.com','amazon':'https://www.amazon.in','flipkart':'https://www.flipkart.com','stackoverflow':'https://stackoverflow.com','linkedin':'https://www.linkedin.com','reddit':'https://www.reddit.com','spotify':'https://open.spotify.com','maps':'https://maps.google.com','chatgpt':'https://chat.openai.com','cricbuzz':'https://www.cricbuzz.com','hotstar':'https://www.hotstar.com'}
APPS={'notepad':'notepad.exe','calculator':'calc.exe','paint':'mspaint.exe','word':'winword.exe','excel':'excel.exe','powerpoint':'powerpnt.exe','chrome':'chrome.exe','firefox':'firefox.exe','vlc':'vlc.exe','cmd':'cmd.exe','command prompt':'cmd.exe','task manager':'taskmgr.exe','file explorer':'explorer.exe','control panel':'control.exe','settings':'ms-settings:','vs code':'code','visual studio code':'code'}

def open_in_chrome(url):
    username=os.environ.get("USERNAME","User")
    for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",rf"C:\Users\{username}\AppData\Local\Google\Chrome\Application\chrome.exe"]:
        if os.path.exists(p): subprocess.Popen([p,url]); return
    webbrowser.open(url)

def open_website(name):
    name=name.strip().lower()
    if 'whatsapp' in name: open_whatsapp(); return
    if 'youtube' in name: open_youtube_only(); return
    for site,url in WEBSITES.items():
        if site in name: speak(r(f"Opening {site.capitalize()}.",f"{site.capitalize()} khol raha hoon.")); open_in_chrome(url); return
    speak(r(f"Opening {name}.",f"{name} khol raha hoon.")); open_in_chrome(name if 'http' in name else f"https://www.{name}.com")

def open_application(name):
    name=name.strip().lower()
    if 'whatsapp' in name: open_whatsapp(); return
    for app,exe in APPS.items():
        if app in name: speak(r(f"Opening {app.title()}.",f"{app.title()} khol raha hoon.")); os.system(f"start {exe}"); return
    speak(r(f"Could not find {name}.",f"{name} nahi mila."))

def system_control(q):
    if 'shutdown' in q: speak(r("Shutting down!","Shutdown!")); time.sleep(2); os.system("shutdown /s /t 1")
    elif 'restart' in q: speak(r("Restarting!","Restart!")); time.sleep(2); os.system("shutdown /r /t 1")
    elif 'sleep' in q: speak(r("Sleep!","Sleep mode!")); os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
    elif 'lock' in q: speak(r("Locking!","Lock!")); os.system("rundll32.exe user32.dll,LockWorkStation")
    elif 'volume up' in q or 'increase volume' in q or 'volume badhao' in q:
        [os.system("nircmd changesysvolume 2000") for _ in range(5)]; speak(r("Volume up!","Volume badha!"))
    elif 'volume down' in q or 'decrease volume' in q or 'volume kam karo' in q:
        [os.system("nircmd changesysvolume -2000") for _ in range(5)]; speak(r("Volume down!","Volume ghata!"))
    elif 'mute' in q: os.system("nircmd mutesysvolume 1"); speak(r("Muted!","Mute!"))
    elif 'unmute' in q: os.system("nircmd mutesysvolume 0"); speak(r("Unmuted!","Unmute!"))
    elif 'screenshot' in q:
        try: import pyautogui; pyautogui.screenshot().save('screenshot.png'); speak(r("Screenshot saved!","Screenshot le liya!"))
        except: speak("Install pyautogui: pip install pyautogui")

JOKES=["Why do programmers prefer dark mode? Because light attracts bugs!","A SQL query walks into a bar: Can I JOIN you?","Why did the developer go broke? He used up all his cache!","I told my computer I needed a break - now it sends Kit-Kat ads."]
FACTS=["Honey never spoils. 3000-year-old Egyptian honey was still edible!","An octopus has three hearts, blue blood, and nine brains!","Python was named after Monty Python, not the snake.","Your brain generates about 23 watts - enough for a small LED!"]

def tell_joke(): speak(random.choice(JOKES))
def tell_fact(): speak(random.choice(FACTS))

def get_smart_reply(q):
    hi=STATE["lang"]=="hi"
    if any(w in q for w in ['hello','hi jarvis','hey jarvis']): return "Hey Prateek! Bolo kya kaam hai?" if hi else f"Hey {OWNER_NAME}! What's up?"
    if any(w in q for w in ['how are you','kaise ho','kaisa hai']): return "Bilkul theek hoon! Sab green hai." if hi else "Running at full power! All systems green."
    if any(w in q for w in ['your name','who are you','tera naam','kaun ho']): return f"Main {ASSISTANT_NAME} hoon - tumhara personal AI!" if hi else f"I am {ASSISTANT_NAME}, your personal AI!"
    if any(w in q for w in ['thank','shukriya','thanks']): return "Koi baat nahi!" if hi else "Always happy to help!"
    if 'i love you' in q: return "Aww! Tum bhi best ho!" if hi else f"You're the best {OWNER_NAME}!"
    return None

def conversation_mode():
    STATE["conv_mode"]=True; STATE["text"]="Conversation Mode ON"
    speak(r(f"Conversation mode on! Say 'exit chat' to stop.",f"Baat karo {OWNER_NAME}! 'Band karo' bolne pe band ho jaunga."))
    while STATE["running"] and STATE["conv_mode"]:
        q=take_command(timeout=8,phrase_limit=15)
        if not q: continue
        if any(w in q for w in ['band karo','exit chat','stop chat','bye','bas karo']): STATE["conv_mode"]=False; speak(r("Done!","Theek hai, band!")); return
        if q.strip() in ['stop','ruko','bas','chup']: stop_speaking(); continue
        STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."
        reply=ask_ai(q) or get_smart_reply(q) or r("Try again!","Dobara poocho!"); speak(reply)

_dictation_mode = False

def speed_type(text: str):
    try:
        import pyautogui as pg, pyperclip; pg.FAILSAFE = False
        time.sleep(0.5); pyperclip.copy(text); pg.hotkey('ctrl', 'v')
        speak(r(f"Typed: {text[:30]}", f"Type kar diya: {text[:30]}"))
    except ImportError: speak("Install pyautogui aur pyperclip: pip install pyautogui pyperclip")
    except Exception as e: print(f"[TYPE ERROR]: {e}"); speak(r("Could not type.", "Type nahi hua."))

def start_dictation_mode():
    global _dictation_mode
    _dictation_mode = True
    speak(r("Dictation mode on! Say 'stop typing' to stop.","Dictation shuru! 'Stop typing' bolne pe band ho jayega."))
    try:
        import pyautogui as pg, pyperclip; pg.FAILSAFE = False
        while _dictation_mode and STATE["running"]:
            q = take_command(timeout=6, phrase_limit=15)
            if not q: continue
            if any(w in q for w in ['stop typing','stop dictation','band karo','typing band']):
                _dictation_mode = False; speak(r("Dictation stopped.", "Dictation band.")); break
            q = q.replace('jarvis','').strip(); pyperclip.copy(q + ' '); pg.hotkey('ctrl', 'v'); time.sleep(0.1)
    except ImportError: speak("Install pyautogui: pip install pyautogui pyperclip")
    _dictation_mode = False

def ai_story_mode():
    speak(r("Story mode! You start — say the first line of the story.","Story mode! Tum shuru karo — pehli line bolo."))
    story_so_far = []; turns = 0
    while STATE["running"] and turns < 10:
        q = take_command(timeout=12, phrase_limit=20)
        if not q: continue
        if any(w in q for w in ['story band','end story','stop story','khatam karo','the end']):
            if story_so_far: speak(r("Great story! The end.", "Wah! Mast story. Khatam."))
            break
        story_so_far.append(f"User: {q}")
        story_context = "\n".join(story_so_far[-6:])
        prompt = (f"We are writing a story together. Here is the story so far:\n{story_context}\n\nContinue the story in 2-3 sentences. Be creative and engaging. End your part at a point where the user can continue. Don't add 'Your turn' or similar prompts.")
        STATE["mode"] = "thinking"; STATE["text"] = "Story likhna..."
        ai_part = ask_ai(prompt)
        if ai_part: story_so_far.append(f"Jarvis: {ai_part}"); speak(ai_part)
        else: speak(r("Your turn!", "Tumhari baari!"))
        turns += 1
    speak(r("Story over! That was fun.", "Story khatam! Mast tha."))

GMAIL_ADDRESS  = ""
GMAIL_APP_PASS = ""

def read_emails(count: int = 5):
    if not GMAIL_ADDRESS or not GMAIL_APP_PASS:
        speak(r("Gmail not configured. Please add your email and App Password in the config.","Gmail setup nahi hai. Code mein GMAIL_ADDRESS aur GMAIL_APP_PASS dalo.")); return
    try:
        import imaplib, email
        from email.header import decode_header
        speak(r("Checking your emails...", "Emails check kar raha hoon..."))
        mail = imaplib.IMAP4_SSL("imap.gmail.com"); mail.login(GMAIL_ADDRESS, GMAIL_APP_PASS); mail.select("inbox")
        _, msgs = mail.search(None, "UNSEEN"); ids = msgs[0].split()
        if not ids: speak(r("No unread emails.", "Koi unread email nahi hai.")); mail.logout(); return
        speak(r(f"You have {len(ids)} unread emails. Reading latest {min(count,len(ids))}.",f"Tumhare {len(ids)} unread emails hain. Latest {min(count,len(ids))} padhta hoon."))
        for uid in ids[-count:][::-1]:
            if STATE["stop_speak"]: break
            _, data = mail.fetch(uid, "(RFC822)"); msg = email.message_from_bytes(data[0][1])
            subj_raw, enc = decode_header(msg["Subject"])[0]
            subject = subj_raw.decode(enc or "utf-8") if isinstance(subj_raw, bytes) else subj_raw
            sender = msg["From"].split("<")[0].strip().replace('"','')
            speak(r(f"From {sender}: {subject}", f"{sender} ki taraf se: {subject}")); time.sleep(0.3)
        mail.logout()
    except imaplib.IMAP4.error: speak(r("Login failed. Check your App Password.", "Login fail! App Password check karo."))
    except Exception as e: print(f"[EMAIL ERROR]: {e}"); speak(r("Could not read emails.", "Emails nahi padh paya."))

def send_email(to_addr: str, subject: str, body: str):
    if not GMAIL_ADDRESS or not GMAIL_APP_PASS: speak(r("Gmail not configured.", "Gmail setup nahi hai.")); return
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        msg = MIMEMultipart(); msg["From"] = GMAIL_ADDRESS; msg["To"] = to_addr
        msg["Subject"] = subject; msg.attach(MIMEText(body, "plain"))
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as s:
            s.login(GMAIL_ADDRESS, GMAIL_APP_PASS); s.sendmail(GMAIL_ADDRESS, to_addr, msg.as_string())
        speak(r(f"Email sent to {to_addr}!", f"Email bhej diya {to_addr} ko!"))
    except Exception as e: print(f"[EMAIL SEND ERROR]: {e}"); speak(r("Could not send email.", "Email nahi gaya."))

def handle_email_command(q: str):
    if any(w in q for w in ['send email','email bhejo','mail bhejo','email karo']):
        speak(r("Who should I send the email to? Say the email address.","Kisko email bhejun? Email address bolo."))
        to_resp = take_command(timeout=8, phrase_limit=8)
        if not to_resp: speak(r("No address heard.","Address nahi suna.")); return
        to_addr = to_resp.replace(' at ', '@').replace(' dot ', '.').replace(' ','').lower()
        speak(r("What is the subject?", "Subject kya hai?")); time.sleep(0.3)
        subj = take_command(timeout=8, phrase_limit=10)
        if not subj: subj = "Message from Jarvis"
        speak(r("What should I write in the email?", "Email mein kya likhun?")); time.sleep(0.3)
        body = take_command(timeout=15, phrase_limit=30)
        if not body: speak(r("No content heard.","Content nahi suna.")); return
        speak(r(f"Sending email to {to_addr} with subject '{subj}'. Confirm? Say yes or no.",f"{to_addr} ko email bhejun, subject '{subj}'? Haan ya na?"))
        conf = take_command(timeout=6, phrase_limit=3)
        if conf and any(w in conf for w in ['yes','haan','ha','ok','bhejo']): send_email(to_addr, subj, body)
        else: speak(r("Email cancelled.","Email cancel."))
        return
    read_emails()

SHORTCUTS_FILE = "jarvis_shortcuts.json"

def load_shortcuts() -> dict:
    try:
        if os.path.exists(SHORTCUTS_FILE):
            with open(SHORTCUTS_FILE,"r",encoding="utf-8") as f: return json.load(f)
    except: pass
    return {}

def save_shortcuts(sc: dict):
    try:
        with open(SHORTCUTS_FILE,"w",encoding="utf-8") as f: json.dump(sc,f,indent=2,ensure_ascii=False)
    except: pass

SHORTCUTS = load_shortcuts()

def add_shortcut():
    speak(r("What should be the shortcut name?","Shortcut ka naam kya ho?"))
    name = take_command(timeout=8, phrase_limit=6)
    if not name: speak(r("No name heard.","Naam nahi suna.")); return
    name = name.replace('jarvis','').strip()
    speak(r(f"Got it — '{name}'. Now what should Jarvis do?",f"Theek hai — '{name}'. Ab Jarvis kya kare?"))
    action = take_command(timeout=10, phrase_limit=15)
    if not action: speak(r("No action heard.","Action nahi suna.")); return
    action = action.replace('jarvis','').strip(); SHORTCUTS[name.lower()] = action; save_shortcuts(SHORTCUTS)
    speak(r(f"Shortcut saved! Now say 'jarvis {name}' anytime.",f"Shortcut save! Ab 'jarvis {name}' bolo kabhi bhi."))

def list_shortcuts():
    if not SHORTCUTS: speak(r("No shortcuts saved yet.","Abhi koi shortcut nahi hai.")); return
    speak(r(f"You have {len(SHORTCUTS)} shortcuts: {', '.join(SHORTCUTS.keys())}",f"Tumhare {len(SHORTCUTS)} shortcuts hain: {', '.join(SHORTCUTS.keys())}"))

def delete_shortcut(name: str):
    if name in SHORTCUTS:
        del SHORTCUTS[name]; save_shortcuts(SHORTCUTS)
        speak(r(f"Shortcut '{name}' deleted.", f"'{name}' shortcut delete ho gaya."))
    else: speak(r(f"No shortcut named '{name}'.", f"'{name}' naam ka koi shortcut nahi."))

def check_and_run_shortcut(q: str) -> bool:
    q_low = q.lower().strip()
    for name, action in SHORTCUTS.items():
        if name in q_low:
            speak(r(f"Running shortcut: {name}", f"Shortcut chala raha hoon: {name}"))
            process_command(action); return True
    return False

MOOD_PLAYLISTS = {
    "sad":"sad emotional hindi songs playlist","dukhi":"sad emotional hindi songs playlist",
    "rone wala":"sad emotional hindi songs playlist","heartbreak":"heartbreak songs hindi playlist",
    "happy":"happy hindi party songs playlist","khush":"happy bollywood songs 2024",
    "mast":"mast bollywood songs playlist","excited":"energetic hype songs hindi",
    "romantic":"romantic hindi love songs playlist","pyaar":"romantic hindi songs playlist",
    "love":"best romantic songs hindi","chill":"chill lofi hindi songs",
    "relax":"relaxing hindi songs playlist","shant":"calm peaceful hindi songs",
    "sona":"sleep music soft songs","neend":"sleep relaxing music hindi",
    "study":"study music lofi beats concentration","padhna":"lofi study music hindi",
    "focus":"focus music deep work beats","concentrate":"concentration study music lofi",
    "workout":"gym workout songs hindi energetic","gym":"gym motivation songs hindi 2024",
    "energy":"high energy workout songs","dance":"dance party hindi songs playlist",
    "bhangra":"bhangra punjabi dance songs","angry":"intense powerful songs hindi",
    "gussa":"rock aggressive songs playlist","morning":"good morning fresh hindi songs",
    "subah":"morning motivation hindi songs","night":"night drive hindi songs playlist",
    "raat":"late night hindi songs chill",
}

def play_mood_music(q: str):
    q_low = q.lower()
    for mood, playlist in MOOD_PLAYLISTS.items():
        if mood in q_low:
            speak(r(f"Playing {mood} music for you!", f"Tumhara {mood} mood — perfect music baja raha hoon!"))
            play_on_youtube(playlist); return
    speak(r("What's your mood right now?","Abhi mood kaisa hai?"))
    mood_resp = take_command(timeout=8, phrase_limit=5)
    if mood_resp:
        for mood, playlist in MOOD_PLAYLISTS.items():
            if mood in mood_resp.lower():
                speak(r(f"{mood.title()} mood! Perfect music incoming.", f"{mood.title()} mood! Bilkul sahi music aata hai."))
                play_on_youtube(playlist); return
    play_on_youtube("best hindi songs 2024 playlist")

SILENT_ON_WORDS  = ['jarvis silent','silent mode','chup raho jarvis','chup ho jao','silent on','chup ho','background mein raho','dosto se baat','friends ke saath']
SILENT_OFF_WORDS = ['jarvis sun','hey jarvis','jarvis wapas','silent off','active ho','active ho jao','wapas aa jao','sun jarvis','jarvis active','ab sun','sun ab']

def enable_silent_mode():
    STATE["silent_mode"]=True; STATE["text"]="Silent Mode ON - Jarvis chup hai"
    print("[SILENT MODE]: ON")
    speak(r("Okay, going silent. Say 'Hey Jarvis' to wake me up.","Theek hai, main chup hoon. 'Hey Jarvis' bolne pe wapas aaunga."))

def disable_silent_mode():
    STATE["silent_mode"]=False; STATE["text"]="Listening..."; print("[SILENT MODE]: OFF")
    speak(r(f"I'm back {OWNER_NAME}! What do you need?",f"Wapas aa gaya {OWNER_NAME}! Kya kaam hai?"))

SYS_TRIGGERS=['shutdown','restart','sleep','volume up','volume down','increase volume','decrease volume','mute','unmute','screenshot','lock','volume badhao','volume kam karo']
GOODBYE_WORDS=['goodbye jarvis','goodbye','bye jarvis','bye','band ho jarvis','deactivate','exit jarvis','stop jarvis','band ho','band kar']

def is_google_search(q):
    if q.strip() in ['google','open google','google kholo']: return False
    if any(t in q for t in ['search for','look up','find on google','google pe search','google pe dhundo','google karo']): return True
    if re.search(r'\bsearch\b',q): return True
    if re.search(r'\bgoogle\b.{4,}',q): return True
    return False

def process_command(query):
    q=query.strip().lower()
    if any(q.startswith(w) or q==w for w in GOODBYE_WORDS):
        speak(f"Goodbye {OWNER_NAME}! Say Hey Jarvis to wake me again.")
        STATE["conv_mode"]=False; STATE["quiz_mode"]=False; STATE["silent_mode"]=False
        STATE["mode"]="idle"; STATE["text"]="Say  Hey Jarvis  to wake me up"; return
    if any(w in q for w in SILENT_ON_WORDS): enable_silent_mode(); return
    if any(w in q for w in SILENT_OFF_WORDS):
        if STATE["silent_mode"]: disable_silent_mode()
        return
    if q in ['stop','ruko','bas','chup','rukja','stop reading','stop it','chup raho','shut up']: stop_speaking(); return
    if any(w in q for w in ['remember','yaad rakhna','note karo','save karo']) or re.search(r'(?:what is my|mera|meri)\s+\w',q): handle_memory_command(q); return
    if any(w in q for w in ['remind me','reminder','yaad dilana','yaad dila do','set reminder']): set_reminder(q); return
    if any(w in q for w in ['daily briefing','briefing','morning briefing','aaj ka update']): daily_briefing(); return
    if any(w in q for w in ['battery','charging','charge kitna','battery kitni','battery status']): get_battery_status(); return
    if any(w in q for w in ['cricket','cricket score','live score','match score','india score','ipl']): get_cricket_score(); return
    if any(w in q for w in list(CRYPTO_MAP.keys())+['stock price','share price','crypto price','ka price','bitcoin','ethereum']): handle_price_command(q); return
    meaning_triggers = ['meaning of','define ','what does','ka matlab','word meaning','matlab kya','matlab batao','ka arth','ka matalab','meaning batao']
    if any(w in q for w in meaning_triggers):
        word = None; skip = {'of','the','a','an','is','in','what','does','mean','kya','hai','ka','ko','se'}; is_hindi_meaning = False
        m = re.search(r'(\w+)\s+(?:ka matlab|ka arth|ka matalab)', q, re.IGNORECASE)
        if m and m.group(1).lower() not in skip: word = m.group(1); is_hindi_meaning = True
        if not word:
            m = re.search(r'(?:meaning of|define|what does)\s+(?:the\s+|a\s+|an\s+)?(\w+)', q, re.IGNORECASE)
            if m and m.group(1).lower() not in skip: word = m.group(1)
        if not word:
            m = re.search(r'(\w+)\s+(?:meaning|matlab|arth)\s*$', q, re.IGNORECASE)
            if m and m.group(1).lower() not in skip: word = m.group(1); is_hindi_meaning = True
        if word: get_word_meaning(word, force_hindi=is_hindi_meaning); return
    trans_triggers = ['translate','translation','hindi mein','hindi me','english mein','ko hindi','ko english','in hindi','in english','ka hindi','ka english','hindi matlab','hindi kya','kya hota hai hindi']
    if any(w in q for w in trans_triggers): handle_translation(q); return
    if any(w in q for w in ['quiz','gk quiz','quiz shuru','start quiz','quiz mode','quiz karo']): threading.Thread(target=start_quiz,daemon=True).start(); return
    if any(w in q for w in ['roast me','roast karo','roast mujhe','mujhe roast']): roast_mode(); return
    if any(w in q for w in ['find file','search file','file dhundho','find my file']):
        pat=re.search(r'(?:find file|search file|file dhundho|find my file|dhundho file)\s+(.+)',q,re.IGNORECASE)
        if pat: search_file(pat.group(1).strip())
        else: speak(r("Which file?","Kaun si file?"))
        return
    if any(w in q for w in ['clipboard','copy kya hai','what did i copy']): read_clipboard(); return
    if any(w in q for w in ['skip ad','ad skip','skip karo']):
        try:
            import pyautogui as pg; pg.FAILSAFE=False; sw,sh=pg.size(); pg.click(int(sw*0.84),int(sh*0.84)); time.sleep(0.5); pg.press('end'); speak(r("Done!","Ho gaya!"))
        except: speak("Install pyautogui.")
        return
    if any(w in q for w in ['close all tabs','saare tabs band','tabs close']):
        try:
            import pyautogui as pg; pg.FAILSAFE=False; pg.hotkey('ctrl','shift','w'); speak(r("All tabs closed!","Saare tabs band!"))
        except: pass
        return
    if any(w in q for w in ['baat karo','talk to me','chat karo','lets chat']): conversation_mode(); return
    if 'whatsapp' in q or any(t in q for t in ['send message','message to','text to','message bhejo','ko message','ko msg','saying']):
        if 'saying' in q and any(t in q for t in ['send','message','text','tell']): handle_whatsapp_command(q); return
        elif 'whatsapp' in q or any(t in q for t in ['message to','text to','message bhejo','ko message','ko msg']): handle_whatsapp_command(q); return
    open_trig=['open ','kholo','start karo','chalu karo','launch']
    if any(q.startswith(t) or (' '+t in q) for t in open_trig) or q.startswith('open '):
        target=q
        for t in ['open ','kholo','start karo','chalu karo','launch']: target=target.replace(t,'').strip()
        if _is_file_command(target): open_file_by_name(target); return
    play_trig=['play','bajao','chalao','baja do','chala do','play kar do','play karo']
    wants_play=any(t in q for t in play_trig); wants_yt=('youtube' in q or 'you tube' in q or bool(re.search(r'\byt\b',q)))
    just_open=q.strip() in ['open youtube','youtube kholo','youtube'] or (wants_yt and not wants_play and len(q.split())<=4)
    if just_open: open_youtube_only(); return
    if wants_play or wants_yt:
        song=q
        for t in play_trig+['youtube','you tube','on','pe','mein','par']: song=song.replace(t,'')
        song=re.sub(r'\byt\b','',song).strip()
        if song: play_on_youtube(song); return
        else: speak(r("Which song?","Kaun sa gana?")); return
    if is_google_search(q):
        c=_extract_search_query(q)
        if c: search_google(c)
        else: speak(r("What to search?","Kya search karu?"))
        return
    if any(q.startswith(t) or (' '+t in q) for t in open_trig) or q.startswith('open '):
        target=q
        for t in ['open ','kholo','start karo','chalu karo','launch']: target=target.replace(t,'').strip()
        if any(a in target for a in APPS): open_application(target); return
        open_website(target); return
    if 'wikipedia' in q: search_wikipedia(q.replace('wikipedia','').strip()); return
    for trig in ['tell me about','explain','who is','who was','what are']:
        if q.startswith(trig):
            topic=q.replace(trig,'').strip(); STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."
            ai_reply=ask_ai(q)
            if ai_reply: speak(ai_reply)
            else: search_wikipedia(topic)
            return
    if q.startswith('what is') and not any(op in q for op in ['+','-','*','/']):
        topic=q.replace('what is','').strip()
        if len(topic.split())<=3: search_wikipedia(topic)
        else:
            STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."
            ai_reply=ask_ai(q)
            if ai_reply: speak(ai_reply)
            else: search_wikipedia(topic)
        return
    if any(w in q for w in ['news','khabar','headlines']):
        t=q
        for w in ['latest news','top news','news about','news on','news','khabar','headlines']: t=t.replace(w,'')
        get_news(t.strip()); return
    if any(w in q for w in ['weather','mausam','temperature']):
        city=q.split('in')[-1].strip() if ' in ' in q else DEFAULT_CITY
        for w in ['weather','mausam','temperature','ka','mein','of','in']: city=city.replace(w,'').strip()
        get_weather(city or DEFAULT_CITY); return
    if any(w in q for w in ['time','baj rahe','kitne baje']): get_time(); return
    if any(w in q for w in ['date','today','aaj ka','kaunsa din']): get_date(); return
    if any(w in q for w in SYS_TRIGGERS): system_control(q); return
    if any(w in q for w in ['calculate','hisab']) or ('what is' in q and any(op in q for op in ['+','-','*','/'])):
        try:
            eq=q.replace('calculate','').replace('hisab karo','').replace('what is','').strip()
            speak(r(f"The answer is {eval(eq)}.",f"Answer hai {eval(eq)}.")); return
        except: speak(r("Could not calculate.","Calculate nahi hua.")); return
    if any(w in q for w in ['joke','funny']): tell_joke(); return
    if any(w in q for w in ['fact','interesting']): tell_fact(); return
    if any(w in q for w in ['type karo','type kar','likhna shuru','dictation','speed type','auto type']):
        if any(w in q for w in ['dictation','likhna shuru','dictation mode']): threading.Thread(target=start_dictation_mode, daemon=True).start()
        else:
            text = re.sub(r'type karo|type kar|likhna shuru|speed type|auto type','',q).strip()
            if text: speed_type(text)
            else:
                speak(r("What should I type?","Kya type karun?"))
                t = take_command(timeout=8, phrase_limit=15)
                if t: speed_type(t.replace('jarvis','').strip())
        return
    if any(w in q for w in ['story mode','kahani sunao','story start','story shuru','ek kahani','tell a story','story banao']):
        threading.Thread(target=ai_story_mode, daemon=True).start(); return
    if any(w in q for w in ['email','emails','inbox','mail bhejo','email bhejo','email check','email padhna']): handle_email_command(q); return
    if any(w in q for w in ['shortcut add','add shortcut','naya shortcut','shortcut banao']): add_shortcut(); return
    if any(w in q for w in ['shortcuts dikhao','list shortcuts','shortcuts kya hain','mere shortcuts']): list_shortcuts(); return
    if any(w in q for w in ['shortcut delete','shortcut hatao','shortcut remove']):
        name = re.sub(r'shortcut delete|shortcut hatao|shortcut remove','',q).strip()
        delete_shortcut(name) if name else speak(r("Which shortcut?","Kaun sa shortcut?")); return
    mood_words = list(MOOD_PLAYLISTS.keys()) + ['mood music','mood song','mood ke hisaab se','vibe music']
    if any(w in q for w in mood_words) or ('music' in q and any(w in q for w in ['mood','vibe','feel'])): play_mood_music(q); return
    if check_and_run_shortcut(q): return
    reply=get_smart_reply(q)
    if not reply:
        STATE["mode"]="thinking"; STATE["text"]="AI Thinking..."; reply=ask_ai(q)
    if reply: speak(reply)
    else: speak(r("Let me search that for you.","Google pe dhundh raha hoon.")); search_google(q)

class JarvisFace:
    W,H=360,400; BG="#020810"; BLUE="#00c8ff"; CYAN="#00ffff"; GOLD="#ffc300"; DIM="#0a3a4a"; GREEN="#00ff88"

    def __init__(self,root):
        self.root=root
        root.title(f"  {ASSISTANT_NAME} v8.10  |  {OWNER_NAME}")
        root.geometry(f"{self.W}x{self.H}+60+40")
        root.configure(bg=self.BG); root.resizable(False,False)
        root.attributes('-topmost',True)
        self.cv=tk.Canvas(root,width=self.W,height=self.H,bg=self.BG,highlightthickness=0); self.cv.pack()
        self._t=0; self._a1=0.0; self._a2=180.0; self._cx=self.W//2; self._cy=self.H//2-20
        self._build(); self._tick()

    def _hex_pts(self,cx,cy,r,off=0):
        return [v for i in range(6) for v in (cx+r*math.cos(math.radians(60*i+off)),cy+r*math.sin(math.radians(60*i+off)))]

    def _build(self):
        cx,cy=self._cx,self._cy
        for row in range(0,self.H+30,30):
            for col in range(0,self.W+35,35): self.cv.create_polygon(self._hex_pts(col,row,14,0),outline="#071520",fill="",width=1)
        self.ring_outer=self.cv.create_oval(cx-130,cy-130,cx+130,cy+130,outline=self.DIM,width=1,dash=(4,6))
        self.ring_mid=self.cv.create_oval(cx-112,cy-112,cx+112,cy+112,outline=self.DIM,width=1)
        self.arc1=self.cv.create_arc(cx-124,cy-124,cx+124,cy+124,start=0,extent=110,outline=self.BLUE,width=3,style=tk.ARC)
        self.arc2=self.cv.create_arc(cx-124,cy-124,cx+124,cy+124,start=180,extent=110,outline=self.CYAN,width=2,style=tk.ARC)
        self.arc3=self.cv.create_arc(cx-100,cy-100,cx+100,cy+100,start=45,extent=70,outline=self.GOLD,width=2,style=tk.ARC)
        b=118
        for sx,sy,dx,dy in [(-1,-1,1,0),(-1,-1,0,1),(1,-1,-1,0),(1,-1,0,1),(-1,1,1,0),(-1,1,0,-1),(1,1,-1,0),(1,1,0,-1)]:
            self.cv.create_line(cx+sx*b,cy+sy*b,cx+sx*b+dx*16,cy+sy*b+dy*16,fill=self.BLUE,width=2)
        self.face_hex=self.cv.create_polygon(self._hex_pts(cx,cy,86,30),outline=self.BLUE,fill="#030f1e",width=2)
        self.inner_hex=self.cv.create_polygon(self._hex_pts(cx,cy,92,30),outline=self.DIM,fill="",width=1)
        self.eli=self.cv.create_rectangle(cx-52,cy-28,cx-10,cy-10,outline=self.CYAN,fill="#002233",width=2)
        self.el=self.cv.create_rectangle(cx-49,cy-25,cx-13,cy-13,fill=self.CYAN,outline="")
        self.eri=self.cv.create_rectangle(cx+10,cy-28,cx+52,cy-10,outline=self.CYAN,fill="#002233",width=2)
        self.er=self.cv.create_rectangle(cx+13,cy-25,cx+49,cy-13,fill=self.CYAN,outline="")
        self.cv.create_polygon([cx-6,cy-6,cx+6,cy-6,cx+4,cy+9,cx-4,cy+9],fill=self.DIM,outline=self.BLUE,width=1)
        for i,yo in enumerate([cy+19,cy+25,cy+31,cy+37]): self.cv.create_rectangle(cx-[42,36,28,18][i],yo,cx+[42,36,28,18][i],yo+4,fill=self.DIM,outline="")
        self.mb=[self.cv.create_rectangle(cx-40+i*11,cy+19,cx-40+i*11+8,cy+38,fill=self.DIM,outline="") for i in range(8)]
        self.ro=self.cv.create_oval(cx-16,cy+46,cx+16,cy+78,outline=self.BLUE,width=2,fill="#020810")
        self.rm=self.cv.create_oval(cx-11,cy+51,cx+11,cy+73,outline=self.CYAN,width=1,fill="#011020")
        self.rc=self.cv.create_oval(cx-6,cy+56,cx+6,cy+68,fill=self.CYAN,outline="")
        self.cv.create_rectangle(0,0,self.W,28,fill="#020f1c",outline=""); self.cv.create_line(0,28,self.W,28,fill=self.DIM,width=1)
        self.cv.create_text(self._cx,10,text=f"J.A.R.V.I.S  |  {OWNER_NAME.upper()}  v8.10",fill=self.BLUE,font=("Consolas",9,"bold"))
        self.cv.create_rectangle(0,self.H-44,self.W,self.H,fill="#020f1c",outline=""); self.cv.create_line(0,self.H-44,self.W,self.H-44,fill=self.DIM,width=1)
        self.mid=self.cv.create_text(self._cx,self.H-30,text="STANDBY",fill=self.DIM,font=("Consolas",11,"bold"))
        self.sid=self.cv.create_text(self._cx,self.H-12,text="Bolo: Jarvis [command]",fill=self.DIM,font=("Consolas",8),width=350)

    def _tick(self):
        mode=STATE["mode"]; cx,cy=self._cx,self._cy; self._t+=1
        spd=0.3 if STATE["silent_mode"] else {"idle":0.6,"listening":4,"thinking":6,"speaking":2}.get(mode,0.6)
        self._a1=(self._a1+spd)%360; self._a2=(self._a2+spd)%360
        self.cv.itemconfig(self.arc1,start=self._a1); self.cv.itemconfig(self.arc2,start=self._a2); self.cv.itemconfig(self.arc3,start=(self._a2*1.5)%360)
        ec="#444444" if STATE["silent_mode"] else {"idle":self.CYAN,"listening":self.GREEN,"thinking":self.GOLD,"speaking":self.BLUE}.get(mode,self.CYAN)
        if STATE["conv_mode"]: ec="#cc88ff"
        if STATE["quiz_mode"]: ec="#ff8800"
        if self._t%90<3:
            self.cv.coords(self.el,cx-49,cy-20,cx-13,cy-18); self.cv.coords(self.er,cx+13,cy-20,cx+49,cy-18)
        else:
            self.cv.coords(self.el,cx-49,cy-25,cx-13,cy-13); self.cv.coords(self.er,cx+13,cy-25,cx+49,cy-13)
        for w in [self.el,self.er]: self.cv.itemconfig(w,fill=ec)
        for w in [self.eli,self.eri]: self.cv.itemconfig(w,outline=ec)
        for i,bar in enumerate(self.mb):
            h=3 if STATE["silent_mode"] else (8+int(16*abs(math.sin(self._t*0.25+i*0.7)))) if mode=="speaking" else (6+int(10*abs(math.sin(self._t*0.15+i*0.5)))) if mode=="listening" else (4+int(6*abs(math.sin(self._t*0.1+i*1.2)))) if mode=="thinking" else 5
            xp=cx-40+i*11; self.cv.coords(bar,xp,cy+38-h,xp+8,cy+38)
            bc="#222222" if STATE["silent_mode"] else {"idle":self.DIM,"listening":self.GREEN,"thinking":self.GOLD,"speaking":self.BLUE}.get(mode,self.DIM)
            if STATE["conv_mode"]: bc="#cc88ff"
            if STATE["quiz_mode"]: bc="#ff8800"
            self.cv.itemconfig(bar,fill=bc)
        pr=6+int(3*abs(math.sin(self._t*0.08))); self.cv.coords(self.rc,cx-pr,cy+62-pr//2,cx+pr,cy+62+pr//2)
        rc2="#333333" if STATE["silent_mode"] else {"idle":self.CYAN,"listening":self.GREEN,"thinking":self.GOLD,"speaking":"#ffffff"}.get(mode,self.CYAN)
        if STATE["conv_mode"]: rc2="#cc88ff"
        self.cv.itemconfig(self.rc,fill=rc2); self.cv.itemconfig(self.rm,outline=rc2)
        fc="#333333" if STATE["silent_mode"] else {"idle":self.BLUE,"listening":self.GREEN,"thinking":self.GOLD,"speaking":"#8888ff"}.get(mode,self.BLUE)
        self.cv.itemconfig(self.face_hex,outline=fc); self.cv.itemconfig(self.arc1,outline=fc)
        lt=" [HI]" if STATE["lang"]=="hi" else " [EN]"
        if STATE["silent_mode"]:
            mid_txt="SILENT"; mid_clr="#444444"; side_txt="Chup hoon - 'Hey Jarvis' bolo"; side_clr="#444444"
        else:
            lbl={"idle":"STANDBY","listening":"LISTENING","thinking":"THINKING","speaking":"SPEAKING"}
            clr={"idle":self.DIM,"listening":self.GREEN,"thinking":self.GOLD,"speaking":self.BLUE}
            pre="CHAT " if STATE["conv_mode"] else "QUIZ " if STATE["quiz_mode"] else ""
            mid_txt=pre+lbl.get(mode,"STANDBY")+lt; mid_clr=clr.get(mode,self.DIM); side_txt=STATE["text"]; side_clr=clr.get(mode,self.DIM)
        self.cv.itemconfig(self.mid,text=mid_txt,fill=mid_clr); self.cv.itemconfig(self.sid,text=side_txt,fill=side_clr)
        if STATE["running"]: self.root.after(40,self._tick)

def assistant_loop():
    print("="*56)
    print(f"   JARVIS v8.10  -  {OWNER_NAME.upper()}  |  INSTANT START")
    print("="*56)
    first_start = True
    while STATE["running"]:
        STATE["mode"]="idle"; STATE["text"]="Say  Hey Jarvis  to wake me up"
        print("[SYSTEM]: Waiting for wake word 'Hey Jarvis'...")
        if first_start:
            threading.Thread(target=wish_me, daemon=True).start()
            first_start = False
        while STATE["running"]:
            if listen_for_wake_word(): break
            time.sleep(0.05)
        if not STATE["running"]: break
        speak(f"Hello {OWNER_NAME}! Jarvis active. How can I help you?")
        STATE["text"]="Listening..."
        _active = True
        while STATE["running"] and _active:
            if STATE["silent_mode"]:
                try:
                    rec=sr.Recognizer(); rec.energy_threshold=300
                    with sr.Microphone() as src:
                        rec.adjust_for_ambient_noise(src,duration=0.15)
                        audio=rec.listen(src,timeout=3,phrase_time_limit=4)
                    heard=rec.recognize_google(audio,language='en-IN').lower()
                    print(f"[SILENT LISTEN]: {heard}")
                    if any(w in heard for w in SILENT_OFF_WORDS+['hey jarvis','jarvis']): disable_silent_mode()
                except: pass
                time.sleep(0.05); continue
            query=take_command(timeout=6,phrase_limit=10)
            if not query: STATE["mode"]="idle"; STATE["text"]="Listening..."; continue
            q_low=query.strip().lower()
            if q_low in ['stop','ruko','bas','chup raho','shut up']: stop_speaking(); continue
            if 'jarvis' not in q_low: print(f"[IGNORED]: {query}"); STATE["mode"]="idle"; STATE["text"]="Listening..."; continue
            clean_query=q_low.replace('jarvis','').strip()
            if not clean_query: continue
            is_goodbye = any(clean_query.startswith(w) or clean_query==w for w in [w.replace('jarvis','').strip() for w in GOODBYE_WORDS])
            if is_goodbye or any(w in clean_query for w in ['goodbye','bye','band ho','band kar','deactivate','exit','stop jarvis']):
                speak(f"Goodbye {OWNER_NAME}! Say Hey Jarvis to wake me again.")
                STATE["conv_mode"]=False; STATE["quiz_mode"]=False; STATE["silent_mode"]=False
                STATE["mode"]="idle"; STATE["text"]="Say  Hey Jarvis  to wake me up"
                _active = False; break
            process_command(clean_query)
            STATE["mode"]="idle"; STATE["text"]="Listening..."; time.sleep(0.1)

if __name__=="__main__":
    threading.Thread(target=_stop_listener_thread,daemon=True).start()
    threading.Thread(target=_battery_watcher,daemon=True).start()
    threading.Thread(target=assistant_loop,daemon=True).start()
    root=tk.Tk(); face=JarvisFace(root)
    root.protocol("WM_DELETE_WINDOW",lambda:(STATE.update({"running":False}),root.destroy()))
    try: root.mainloop()
    except: STATE["running"]=False