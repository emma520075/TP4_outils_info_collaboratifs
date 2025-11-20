import streamlit as st
from PIL import Image
import piexif

# Fonction pour convertir un float en format rationnel DMS attendu par piexif
def deg_to_dms_rational(deg_float):
    deg_float = abs(deg_float)              # Valeur absolue
    deg = int(deg_float)                    # Degrés entiers
    min_float = (deg_float - deg) * 60      # Minutes décimales
    minutes = int(min_float)                 # Minutes entières
    sec_float = (min_float - minutes) * 60  # Secondes décimales
    seconds = int(round(sec_float * 100))   # Secondes * 100 pour précision

    # Retour au format liste de tuples (numérateur, dénominateur)
    return [(deg, 1), (minutes, 1), (seconds, 100)]

# Titre de l'application
st.title("TP 4 – Outils informatiques collaboratifs")

# Upload de l’image depuis l’ordinateur
uploaded_file = st.file_uploader(
    "Insérez une photographie",
    type=["jpg", "jpeg", "png"],
    key="unique_file_uploader"
)

if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Image chargée", width="stretch")

    # Lecture des métadonnées EXIF avec piexif
    exif_dict = piexif.load(image.info.get("exif", b""))

    # Afficher un résumé des tags EXIF détectés
    st.subheader("Métadonnées EXIF détectées")
    if exif_dict:
        for ifd_name, ifd_dict in exif_dict.items():
            if ifd_dict:
                st.write(f"{ifd_name}: {len(ifd_dict)} tags")
    else:
        st.info("Pas de métadonnées EXIF détectées")

    # Formulaire pour modifier les coordonnées GPS
    st.subheader("Modifier les coordonnées GPS")
    with st.form("gps_form"):
        lat = st.number_input("Latitude (ex : 48.8566)", format="%.6f")
        lon = st.number_input("Longitude (ex : 2.3522)", format="%.6f")
        gps_submit = st.form_submit_button("Modifier GPS")

    if gps_submit:
        # Préparation des données GPS au format EXIF avec piexif
        gps_ifd = {
            piexif.GPSIFD.GPSLatitudeRef: b'N' if lat >= 0 else b'S',
            piexif.GPSIFD.GPSLatitude: deg_to_dms_rational(lat),
            piexif.GPSIFD.GPSLongitudeRef: b'E' if lon >= 0 else b'W',
            piexif.GPSIFD.GPSLongitude: deg_to_dms_rational(lon),
        }

        # Mise à jour (ou création) de la section GPS
        exif_dict["GPS"] = gps_ifd

        # Création des bytes EXIF
        exif_bytes = piexif.dump(exif_dict)

        # Sauvegarde de la nouvelle image avec les nouveaux EXIF GPS
        new_image_path = "image_gps_modifiee.jpg"
        image.save(new_image_path, "jpeg", exif=exif_bytes)

        st.success("✔ GPS EXIF modifiés avec succès !")

        # Vérification des coordonnées dans l’image modifiée
        new_image = Image.open(new_image_path)
        new_exif_dict = piexif.load(new_image.info.get("exif", b""))

        if new_exif_dict and new_exif_dict.get("GPS"):
            gps_data = new_exif_dict["GPS"]
            lat_ref = gps_data.get(piexif.GPSIFD.GPSLatitudeRef, b'').decode()
            lon_ref = gps_data.get(piexif.GPSIFD.GPSLongitudeRef, b'').decode()
            lat_val = gps_data.get(piexif.GPSIFD.GPSLatitude)
            lon_val = gps_data.get(piexif.GPSIFD.GPSLongitude)
            st.write("Coordonnées GPS dans l'image modifiée :")
            st.write(f"Latitude : {lat_val} {lat_ref}")
            st.write(f"Longitude : {lon_val} {lon_ref}")
        else:
            st.info("Les données GPS ne sont pas présentes dans l'image modifiée.")

        # Bouton pour télécharger l’image modifiée
        with open(new_image_path, "rb") as file_bytes:
            st.download_button(
                label="Télécharger l'image modifiée",
                data=file_bytes,
                file_name="image_gps_modifiee.jpg",
                mime="image/jpeg"
            )

