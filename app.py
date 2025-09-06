import streamlit as st
import cv2
import numpy as np
from PIL import Image

st.set_page_config(page_title="PSA Digital Light", layout="wide")

st.title("✨ PSA Digital Light (Beta)")
st.write("Lade ein Bild deiner Pokémon-Karte hoch und erhalte eine Einschätzung zu Centering, Overlay und PSA-Grade.")

uploaded_file = st.file_uploader("Bild hochladen", type=["jpg", "jpeg", "png"])

def calculate_centering_and_overlay(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY_INV)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if len(contours) == 0:
        return None, None

    c = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(c)

    # Overlay zeichnen
    overlay = img.copy()
    cv2.rectangle(overlay, (x, y), (x + w, y + h), (0, 255, 0), 4)  # grünes Rechteck
    cv2.line(overlay, (x + w//2, y), (x + w//2, y + h), (255, 0, 0), 2)  # vertikale Mittellinie
    cv2.line(overlay, (x, y + h//2), (x + w, y + h//2), (255, 0, 0), 2)  # horizontale Mittellinie

    # Abstände
    img_h, img_w = img.shape[:2]
    left = x
    right = img_w - (x + w)
    top = y
    bottom = img_h - (y + h)

    horizontal_total = left + right
    vertical_total = top + bottom
    if horizontal_total == 0 or vertical_total == 0:
        return None, overlay

    left_ratio = round((left / horizontal_total) * 100, 1)
    right_ratio = round((right / horizontal_total) * 100, 1)
    top_ratio = round((top / vertical_total) * 100, 1)
    bottom_ratio = round((bottom / vertical_total) * 100, 1)

    return (left_ratio, right_ratio, top_ratio, bottom_ratio), overlay

def psa_grade_from_centering(ratios):
    left, right, top, bottom = ratios
    psa10 = (min(left, right) >= 45 and max(left, right) <= 55) and \
            (min(top, bottom) >= 45 and max(top, bottom) <= 55)
    psa9 = (min(left, right) >= 40 and max(left, right) <= 60) and \
           (min(top, bottom) >= 40 and max(top, bottom) <= 60)

    if psa10:
        return "Gem Mint 10"
    elif psa9:
        return "Mint 9"
    else:
        return "Near Mint to Excellent (PSA 7–8)"

def analyze_edges(img):
    """Einfache Analyse für Whitening und Ecken."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 100, 200)

    # Summe der "hellen Punkte" an den Kartenrändern
    whitening_score = np.sum(edges) / 255

    if whitening_score < 5000:
        return "Sehr saubere Kanten und Ecken ✅"
    elif whitening_score < 15000:
        return "Leichtes Whitening oder minimale Gebrauchsspuren ⚠️"
    else:
        return "Deutlich sichtbares Whitening / Ecken beschädigt ❌"

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    img = np.array(image)

    results, overlay = calculate_centering_and_overlay(img)

    if results:
        left_ratio, right_ratio, top_ratio, bottom_ratio = results
        st.image(overlay, caption="Overlay mit Rändern & Mittellinien", use_column_width=True)

        st.subheader("📊 Centering:")
        st.write(f"Links/Rechts: {left_ratio}% / {right_ratio}%")
        st.write(f"Oben/Unten: {top_ratio}% / {bottom_ratio}%")

        grade = psa_grade_from_centering(results)
        st.subheader("🎯 Vorläufige PSA-Einschätzung:")
        st.success(f"Voraussichtlicher PSA-Grade: **{grade}**")

        edge_feedback = analyze_edges(img)
        st.subheader("🔎 Kanten- & Eckenanalyse:")
        st.write(edge_feedback)

    else:
        st.error("❌ Karte konnte nicht erkannt werden. Bitte probiere ein klareres Bild mit neutralem Hintergrund.")
