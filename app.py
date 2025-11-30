
"""
Social Media Agent — Multi-variant captions
"""
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")   # load once here

import streamlit as st
import json, csv, io, random, re
from datetime import datetime, timedelta

# Try to detect groq (optional)
try:
    import importlib, importlib.util
    groq_spec = importlib.util.find_spec("groq")
    GROQ_AVAILABLE = groq_spec is not None
except Exception:
    GROQ_AVAILABLE = False

PLATFORMS = ["Instagram", "X/Twitter", "LinkedIn", "Facebook", "TikTok", "YouTube Shorts"]

AUDIENCE_PRESETS = [
    "Engineering students",
    "College students",
    "Young professionals",
    "Urban commuters",
    "Fitness enthusiasts",
    "Eco-conscious shoppers",
    "Parents",
    "Office workers",
    "Outdoor lovers",
    "Other (custom)"
]

OPENERS = {
    "casual": [
        "Big news —", "Hey friends,", "Good news!", "Guess what?", "Hot off the press:"
    ],
    "professional": [
        "Introducing", "We are pleased to announce", "Now available:", "Launch update:"
    ],
    "motivational": [
        "Make a change today —", "Start your journey:", "Take a step forward:"
    ],
    "friendly": [
        "Meet our new", "Say hello to", "Everyone's loving our"
    ],
    "humorous": [
        "Sip, sip hooray —", "Thirst? Not anymore.", "Bottle up the good vibes:"
    ]
}

BODY_TEMPLATES = {
    "instagram": [
        "{brief} Perfect for {audience}. Tap the link in bio to learn more.",
        "{brief} Eco-friendly & stylish — made for {audience}. Grab yours today!",
        "{brief} Small choice. Big impact. Join {audience} choosing sustainability.",
        "{brief} Crafted to last and reduce waste — ideal for {audience}."
    ],
    "x/twitter": [
        "{brief} #{short_tag}",
        "{brief} — sustainable choice for {audience}.",
        "{brief} #Eco #Sustainable",
        "{brief} Now available for {audience}."
    ],
    "linkedin": [
        "{brief} Designed for {audience} seeking sustainable options.",
        "{brief} Our team is proud to present a sustainable solution."
    ],
    "facebook": [
        "{brief} Share with friends who care about the planet — ideal for {audience}.",
        "{brief} Family-friendly and eco-friendly. Perfect for {audience}.",
        "{brief} Join {audience} choosing sustainability every day."
    ],
    "tiktok": [
        "{brief} Quick demo — watch now! 🎥",
        "{brief} Tag a friend who needs this! 🎉",
        "{brief} Fun, fast, sustainable — perfect for {audience}."
    ],
    "youtube shorts": [
        "{brief} Watch the quick unboxing!",
        "{brief} Short demo — learn more."
    ]
}

CLOSERS = [
    "Shop now.", "Link in bio.", "Limited stock.", "Grab yours today!",
    "Sustainable choice.", "Order today."
]

HASHTAGS_POOL = [
    ["#Eco", "#Sustainable", "#GoGreen", "#ZeroWaste"],
    ["#NewArrival", "#EcoFriendly", "#MustHave", "#SustainableStyle"],
    ["#ProductLaunch", "#GreenLiving", "#ConsciousChoice"],
    ["#StudentLife", "#CampusEssentials", "#StudySmart"],
    ["#HealthyLiving", "#ZeroWaste", "#Reusable"]
]

def choose(seq):
    return random.choice(seq) if seq else ""

def make_short_tag(brief):
    words = re.findall(r"[A-Za-z0-9]+", brief)
    for w in words:
        if len(w) >= 3 and w.lower() not in ["the","and","for","our","your","with","made"]:
            return w.capitalize()
    return "Eco"

def pick_hashtags():
    return ", ".join(random.choice(HASHTAGS_POOL)[:random.randint(2,4)])

def generate_variants(platform, brief, audience, tone, n_variants=3):
    variants = []
    p = platform.lower()
    short_tag = make_short_tag(brief)
    body_set = BODY_TEMPLATES.get(p, BODY_TEMPLATES["instagram"])
    for i in range(n_variants):
        opener = ""
        if random.random() < 0.7:
            opener = choose(OPENERS.get(tone.lower(), OPENERS["casual"]))
        body = choose(body_set).format(brief=brief, audience=audience, short_tag=short_tag)
        closer = ""
        if random.random() < 0.6:
            closer = choose(CLOSERS)

        emoji_tail = " 🌿💧" if p in ["instagram","tiktok"] else ""
        caption = " ".join([x for x in [opener, body, closer] if x]).strip()
        hashtags = pick_hashtags()

        if random.random() < 0.4:
            caption += " " + choose(["Limited-time offer.", "Shop now.", "Link in bio."])

        variants.append({
            "caption": caption.strip() + emoji_tail,
            "hashtags": hashtags,
            "image_prompt": ""
        })
    return variants

def generate_plan(api_key_local, platforms, brief, audience, tone, start_date, days, variants_per_post=3):
    rows = []
    for d in range(days):
        date_dt = start_date + timedelta(days=d)
        date_str = date_dt.strftime("%Y-%m-%d")

        for platform in platforms:
            hour = random.choice([9,11,13,15,18,20])
            scheduled = date_dt.replace(hour=hour, minute=0, second=0)

            variants = []
            while len(variants) < variants_per_post:
                variants.append(generate_variants(platform, brief, audience, tone, 1)[0])

            rows.append({
                "date": date_str,
                "platform": platform,
                "scheduled_datetime": scheduled.isoformat(),
                "variants": variants,
                "chosen_index": 0
            })
    return rows

def rows_to_csv_bytes(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=["date","platform","scheduled_datetime","caption","hashtags"])
    writer.writeheader()
    for r in rows:
        chosen = r["variants"][r.get("chosen_index",0)]
        writer.writerow({
            "date": r["date"],
            "platform": r["platform"],
            "scheduled_datetime": r["scheduled_datetime"],
            "caption": chosen["caption"],
            "hashtags": chosen["hashtags"]
        })
    return out.getvalue().encode("utf-8")

# -------------------------- UI --------------------------

st.set_page_config(page_title="Social Media Agent — Variants", layout="wide")
st.title("Social Media Agent — Unique Caption Variants")

with st.sidebar:

    # ❌ CREDENTIALS SECTION REMOVED COMPLETELY

    st.header("Content Options")
    platforms = st.multiselect("Platforms", PLATFORMS, default=["Instagram"])
    brief = st.text_area("Brief", value="Announcing our eco-friendly water bottles.")

    audience_choice = st.selectbox("Target audience", AUDIENCE_PRESETS)
    if audience_choice == "Other (custom)":
        aud_custom = st.text_input("Custom audience")
        audience = aud_custom if aud_custom.strip() else "General audience"
    else:
        audience = audience_choice

    tone = st.selectbox("Tone", ["Casual", "Professional", "Motivational", "Friendly", "Humorous"])
    start_date = st.date_input("Start date", value=datetime.now().date())
    days = st.number_input("Days", min_value=1, max_value=30, value=3)
    variants_per = st.number_input("Variants per post", min_value=1, max_value=6, value=3)

if st.button("Generate Content"):
    with st.spinner("Working..."):
        plan = generate_plan((api_key or "").strip(), platforms, brief, audience, tone,
                             datetime.combine(start_date, datetime.min.time()), int(days), int(variants_per))
        st.session_state["plan"] = plan
    st.success("Generated!")

if "plan" in st.session_state:
    plan = st.session_state["plan"]

    rows = []
    for i, r in enumerate(plan):
        chosen = r["variants"][r["chosen_index"]]
        rows.append({
            "idx": i,
            "date": r["date"],
            "platform": r["platform"],
            "caption": chosen["caption"],
            "hashtags": chosen["hashtags"],
            "scheduled_datetime": r["scheduled_datetime"]
        })

    import pandas as pd
    df = pd.DataFrame(rows)
    st.dataframe(df, height=420)

    st.download_button("Download CSV", rows_to_csv_bytes(plan), "content_plan.csv", "text/csv")

    st.markdown("---")
    st.subheader("Edit & Choose Captions")

    idx = st.number_input("Post index", 0, len(plan)-1, 0)
    post = plan[idx]

    st.markdown(f"### Post {idx} — {post['platform']} — {post['date']}")

    for vi, v in enumerate(post["variants"]):
        st.markdown(f"**Variant {vi+1}**")
        st.text_area(f"Caption {vi+1}", v["caption"], key=f"cap_{idx}_{vi}", height=100)
        st.write("Hashtags:", v["hashtags"])
        st.write("---")

    chosen = st.radio("Choose variant", [f"Variant {i+1}" for i in range(len(post["variants"]))])
    chosen_idx = int(chosen.split()[-1]) - 1

    if st.button("Save variant choice"):
        post["chosen_index"] = chosen_idx
        st.success("Saved!")

    if st.button("Save edited caption"):
        ch = post["chosen_index"]
        edited = st.session_state.get(f"cap_{idx}_{ch}")
        if edited:
            post["variants"][ch]["caption"] = edited
            st.success("Caption updated!")
        else:
            st.error("Edit the caption first.")
