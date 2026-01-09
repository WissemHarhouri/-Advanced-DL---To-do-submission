import re
import unicodedata
from typing import Any

def _extract_str(obj: Any) -> str:
    # Récursivement, cherche une chaîne dans tuple/liste
    if isinstance(obj, str):
        return obj
    if isinstance(obj, (tuple, list)):
        for item in obj:
            s = _extract_str(item)
            if s:
                return s
        return ""
    return ""

def preprocess_text_for_rag(text: Any) -> str:
    text = _extract_str(text)
    if not isinstance(text, str):
        return ""

    # Supprimer les balises HTML
    text = re.sub(r'<[^>]+>', '', text)

    # Supprimer les URLs
    text = re.sub(r'https?://\S+|www\.\S+', '', text)

    # Supprimer les adresses e-mail
    text = re.sub(r'\S+@\S+', '', text)

    # Supprimer les caractères non imprimables et les caractères de contrôle
    text = ''.join(c for c in text if c.isprintable())

    # Supprimer les caractères accentués (normalisation Unicode)
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')

    # Remplacer les caractères de ponctuation multiple
    text = re.sub(r'[?!]{2,}', '.', text)
    text = re.sub(r'\.{2,}', '.', text)

    # Supprimer les caractères spéciaux inutiles (mais garder la ponctuation de base)
    text = re.sub(r'[^\w\s\.\,\?\!\:\;\-\']', '', text)

    # Normaliser les espaces
    text = re.sub(r'\s+', ' ', text)

    # Nettoyer les débuts/fin
    text = text.strip()

    return text
