# Exhibit B — Łódź → Silicon Valley: Jack Tramiel Museum 🏛️

Eine interaktive Desktop-Anwendung (GUI) geschrieben in Python, die Museumsbesuchern das Leben und Vermächtnis von Jack Tramiel (Gründer von Commodore Business Machines und Retter von Atari) näherbringt. Die App kombiniert eine ansprechende Benutzeroberfläche mit einem **vollständig lokal ausgeführten KI-Museumsguide**.

---

## 🚀 Features

- **Interaktive Zeitleiste (Timeline):** Eine elegante, einklappbare Übersicht der wichtigsten Lebensstationen von Jack Tramiel – von seiner Geburt in Łódź über das Überleben des Holocausts bis hin zum Aufbau des Heimcomputer-Imperiums in Silicon Valley.
- **Lokaler KI-Chatbot:** Ein integrierter Museums-Roboter, der Fragen basierend auf historischen Fakten beantwortet.
- **100% Offline & Datenschutzfreundlich:** Es werden keine externen APIs (wie OpenAI) benötigt. Das KI-Modell (`TinyLlama-1.1B-Chat`) läuft komplett lokal auf deinem Prozessor oder deiner Grafikkarte.
- **Sicheres Multithreading:** Das Laden des Modells und die Textgenerierung erfolgen in Hintergrundprozessen (`threading`), sodass das Anwendungsfenster zu jeder Zeit flüssig reagiert und nicht einfriert.
- **Retro-Cyberpunk-Design:** Eine kontrastreiche, dunkle Farbpalette, die optisch an die Ära der frühen Heimcomputer und Terminals angelehnt ist.

---

## 🛠️ Systemvoraussetzungen & Bibliotheken

Da das KI-Modell lokal auf deinem Computer ausgeführt wird, benötigt die App beim ersten Start eine aktive Internetverbindung, um das Modell (~2.5 GB) automatisch von Hugging Face herunterzuladen. Danach läuft sie komplett offline.

### Voraussetzungen:
- Python 3.8 oder neuer
- Ein Computer mit ausreichend Arbeitsspeicher (RAM). Auf Macs mit Apple Silicon (M1/M2/M3) wird die Hardwarebeschleunigung (MPS) automatisch genutzt.

### Benötigte Bibliotheken:
- `tkinter` (In den meisten Python-Installationen bereits integriert)
- `torch` (PyTorch für das neuronale Netzwerk)
- `transformers` (Hugging Face Suite zur Steuerung des Modells)

---

## 📦 Installation und Start

Folge diesen einfachen Schritten, um das Projekt auf deinem eigenen Computer auszuführen:

### 1. Repository herunterladen oder klonen
Lade dir den Quellcode herunter und öffne deinen Terminal / deine Eingabeaufforderung in diesem Projektordner.

### 2. Abhängigkeiten installieren
Erstelle eine Datei namens `requirements.txt` in diesem Ordner mit folgendem Inhalt:
`torch`
`transformers`

Installiere die Bibliotheken anschließend über dein Terminal:
`pip install -r requirements.txt`

### 3. Die App starten
Führe das Hauptskript aus:
`python Jack_Tramiel_App.py`

---

## 🤖 Technische Details zur KI

- **Modell:** `TinyLlama/TinyLlama-1.1B-Chat-v1.0`
- **Prompt-Engineering:** Die KI wird durch einen strengen System-Prompt gesteuert. Sie ist darauf trainiert, präzise, einzeilige Antworten auf Deutsch zu geben und sich strikt an die vorgegebenen historischen Meilensteine zu halten. Kennt sie eine Antwort nicht, antwortet sie exakt mit *"Unbekannt"*.
- **Temperatur-Einstellung:** Mit einer `temperature=0.01` ist das Modell extrem deterministisch eingestellt, um "Halluzinationen" (Erfindungen von Fakten) effektiv zu unterdrücken.

---

## 📜 Lizenz & Urheberrecht

Entwickelt als UI- und KI-Testprojekt für das virtuelle **Jack Tramiel Museum (Exhibit B)**. 

> *"Computers for the masses, not the classes."* — Jack Tramiel
