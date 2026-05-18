"""
Exhibit B — Łódź → Silicon Valley
Jack Tramiel Museum — UI TEST (AI Activated)
"""

# Importiert Werkzeuge für das Betriebssystem, um Warnungen zu unterdrücken.
import os
os.environ["TK_SILENCE_DEPRECATION"] = "1"

# Importiert Werkzeuge für parallele Prozesse (damit die App nicht einfriert), 
# grafische Fenster (tkinter) und die KI-Modelle.
import threading
import tkinter as tk
from tkinter import scrolledtext
from typing import Any, List, Optional, Tuple

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


# --- 1. DATEN UND EINSTELLUNGEN ---

# Definiert welches KI-Modell aus dem Internet geladen werden soll.
MODEL_ID: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"

# Die strengen Regeln für die KI. Die KI bekommt diesen Text heimlich bei jeder Frage mitgeschickt,
# damit sie weiß, wie sie sich verhalten soll und welche Fakten sie nutzen darf.
SYSTEM_PROMPT: str = """You are a museum robot. You must answer in exactly ONE short sentence. 
Do not explain yourself. Do not add filler words. Output your final answer in GERMAN.
FACTS ABOUT JACK TRAMIEL:
- Geboren: 1928, Lodz, Polen.
- Gründung Commodore: 1954.
- Release C64: 1982.
- Kauf Atari: 1984.
- Motto: 'Computers for the masses, not the classes.'
If the answer is not in these facts, reply EXACTLY with: 'Unbekannt.'"""

# Die Daten für die Zeitleiste auf der linken Seite.
# Jede Zeile enthält: (Jahr, Kurztitel, ausführliche Beschreibung).
TIMELINE: List[Tuple[int, str, str]] = [
    (1928, "Geburt in Łódź", "Idek Tramielski wird in Łódź, Polen, in eine jüdische Familie geboren. Später ändert er seinen Namen in den USA zu Jack Tramiel."),
    (1940, "Łódź Ghetto", "Nach der deutschen Besetzung wird die Familie in das Ghetto Litzmannstadt (Łódź) gezwungen, wo Jack in einer Kleiderfabrik arbeitet."),
    (1944, "Deportation nach Auschwitz", "Deportation in das KZ Auschwitz. Sein Vater stirbt im Arbeitslager Ahlem; Jack überlebt knapp bis zur Rettung."),
    (1945, "Befreiung", "Befreiung durch die 84. US-Infanterie-Division im April 1945. Er verbringt einige Zeit in Deutschland, bevor er auswandert."),
    (1947, "Einwanderung in die USA", "Ankunft in New York. Er tritt der US Army bei und lernt dort, mechanische Büroausrüstung und Schreibmaschinen zu reparieren."),
    (1954, "Gründung Commodore", "Gründung von Commodore Business Machines in der Bronx, zunächst als Reparaturwerkstatt für Schreibmaschinen, später Fokus auf Taschenrechner."),
    (1982, "Release des C64", "Markteinführung des Commodore 64. Durch aggressive Preiskämpfe wird er zum meistverkauften einzelnen Computermodell der Geschichte (~17 Mio. Stück)."),
    (1984, "Übernahme von Atari", "Nach einem Streit mit dem Hauptaktionär verlässt er Commodore und kauft kurz darauf die Consumer-Sparte des Rivalen Atari."),
    (2012, "Tod in Kalifornien", "Jack Tramiel stirbt im Alter von 83 Jahren in Monte Sereno, Kalifornien. Er hinterlässt ein enormes Erbe in der Heimcomputer-Industrie."),
]


# --- 2. FARBEN FÜR DAS DESIGN ---

# Speichert die Farbcodes für das Fenster, damit sie im restlichen Code leichter verwendet werden können.
BG_DARK: str   = "#1a1a2e"
BG_PANEL: str  = "#0f3460"
FG_TEXT: str   = "#c8c8c8"
FG_RED: str    = "#e94560"
FG_WHITE: str  = "#ffffff"


# --- 3. EIGENE BENUTZEROBERFLÄCHEN-BAUTEILE ---

class ExpandableItem(tk.Frame):
    """
    Diese Klasse erstellt ein aufklappbares Textfeld für die Zeitleiste.
    """

    def __init__(self, parent: tk.Widget, year: int, title: str, details: str) -> None:
        # Bereitet das Rahmen-Element vor.
        super().__init__(parent, background=BG_PANEL)
        self.expanded: bool = False
        self.title_text: str = f"▶  {year} — {title}"
        self.details: str = details
        
        # Erstellt die Überschrift, auf die man später klicken kann.
        self.header: tk.Label = tk.Label(
            self, text=self.title_text, 
            background=BG_PANEL, foreground=FG_WHITE,
            font=("Courier", 11, "bold"), anchor="w", cursor="hand2"
        )
        # Platziert die Überschrift sichtbar im Fenster.
        self.header.pack(fill=tk.X, padx=5, pady=(8, 0))
        # Verknüpft einen Mausklick auf die Überschrift mit der Funktion "toggle".
        self.header.bind("<Button-1>", self.toggle)
        
        # Erstellt den Textbereich für die Details, ABER macht ihn noch nicht sichtbar.
        self.body: tk.Label = tk.Label(
            self, text=self.details, 
            background=BG_PANEL, foreground=FG_TEXT,
            font=("Courier", 10), anchor="w", justify=tk.LEFT, wraplength=340
        )
        
    def toggle(self, event: Optional[tk.Event] = None) -> None:
        # Diese Funktion blendet den Detail-Text ein oder aus.
        self.expanded = not self.expanded
        
        if self.expanded:
            # Ändert den Pfeil nach unten, färbt ihn rot und blendet den Text ein (.pack).
            self.header.configure(text=self.title_text.replace("▶", "▼"), foreground=FG_RED)
            self.body.pack(fill=tk.X, padx=25, pady=(4, 5))
        else:
            # Ändert den Pfeil zurück, färbt ihn weiß und blendet den Text wieder aus (.pack_forget).
            self.header.configure(text=self.title_text, foreground=FG_WHITE)
            self.body.pack_forget()


# --- 4. HAUPTPROGRAMM ---

class App:
    """
    Das ist das Hauptfenster der App, das alles zusammenhält.
    """

    def __init__(self, root: tk.Tk) -> None:
        # Legt die Grundeinstellungen des Fensters (Titel, Größe, Hintergrundfarbe) fest.
        self.root: tk.Tk = root
        self.model: Optional[Any] = None
        self.tokenizer: Optional[Any] = None

        self.root.title("You Don't Know Jack — Exhibit B")
        self.root.geometry("1100x700")
        self.root.configure(background=BG_DARK)

        # Ruft die Funktion auf, die alle Knöpfe und Felder auf dem Bildschirm platziert.
        self._build()

        # Startet das Herunterladen und Laden der KI im Hintergrund.
        # "daemon=True" bedeutet, dass dieser Ladevorgang sofort abgebrochen wird, wenn man das Fenster schließt.
        threading.Thread(target=self._load_model, daemon=True).start()

    def _build(self) -> None:
        # Baut das große Titel-Banner ganz oben.
        tk.Label(
            self.root,
            text="★  YOU DON'T KNOW JACK  ★   Exhibit B: Łódź → Silicon Valley",
            background=FG_RED, foreground=FG_WHITE,
            font=("Courier", 13, "bold"), pady=8
        ).pack(side=tk.TOP, fill=tk.X)

        # Erstellt einen Rahmen für den restlichen Platz unter dem Titel.
        main: tk.Frame = tk.Frame(self.root, background=BG_DARK)
        main.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=6, pady=6)

        # Erstellt die linke Spalte für die Zeitleiste (feste Breite von 400).
        left: tk.Frame = tk.Frame(main, background=BG_PANEL, bd=0, width=400)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 4))
        left.pack_propagate(False) # Verhindert, dass sich die Spalte ungewollt vergrößert.

        # Überschrift für die linke Spalte.
        tk.Label(
            left,
            text="[ TIMELINE ] (Klicken zum Ausklappen)",
            background=FG_RED, foreground=FG_WHITE,
            font=("Courier", 12, "bold")
        ).pack(fill=tk.X)

        # Geht die TIMELINE-Daten von ganz oben durch und baut für jeden Eintrag
        # ein "ExpandableItem" in die linke Spalte ein.
        for year, title, details in TIMELINE:
            item = ExpandableItem(left, year, title, details)
            item.pack(fill=tk.X)

        # Erstellt die rechte Spalte für den KI-Chat.
        right: tk.Frame = tk.Frame(main, background=BG_PANEL, bd=0)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Überschrift für den Chat.
        tk.Label(
            right,
            text="[ KI-CHAT ]  Frag den Museumsguide",
            background=FG_RED, foreground=FG_WHITE,
            font=("Courier", 12, "bold")
        ).pack(fill=tk.X)

        # Erstellt das große Textfeld, in dem der Chatverlauf angezeigt wird.
        # "state=tk.DISABLED" bedeutet, dass der Nutzer nicht selbst in dieses Feld tippen kann.
        self.chat: scrolledtext.ScrolledText = scrolledtext.ScrolledText(
            right,
            background=BG_DARK, foreground=FG_TEXT,
            font=("Courier", 11), wrap=tk.WORD,
            state=tk.DISABLED, bd=0,
        )
        self.chat.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)

        # Erstellt den Balken unten rechts für die Eingabezeile und den Button.
        input_bar: tk.Frame = tk.Frame(right, background=BG_PANEL)
        input_bar.pack(fill=tk.X, padx=4, pady=(0, 4))

        # Das Feld, in das der Nutzer seine Frage eintippt.
        self.entry: tk.Entry = tk.Entry(
            input_bar,
            background="#2a2a4e", foreground=FG_WHITE,
            insertbackground=FG_WHITE,
            font=("Courier", 11), bd=0, relief=tk.FLAT
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5, padx=(0, 4))
        # Sorgt dafür, dass die Funktion "_send" ausgelöst wird, wenn man Enter drückt.
        self.entry.bind("<Return>", self._send)

        # Der Senden-Button. Er ist am Anfang deaktiviert, weil die KI noch lädt.
        self.send_btn: tk.Button = tk.Button(
            input_bar,
            text="SENDEN",
            background=FG_RED, foreground=FG_WHITE, activebackground="#c73652",
            font=("Courier", 11, "bold"),
            bd=0, relief=tk.FLAT, padx=10,
            command=self._send,
            state=tk.DISABLED   
        )
        self.send_btn.pack(side=tk.LEFT, ipady=5)

        # Schreibt die ersten Begrüßungsnachrichten in den Chat.
        self._write("Willkommen! Frag mich etwas über Jack Tramiel.\n\n")
        self._write("Modell wird geladen… bitte warten (Dies kann beim ersten Mal dauern).\n\n")

    def _write(self, text: str) -> None:
        # Hilfsfunktion, um Text in den Chat zu schreiben.
        # Sie entsperrt das Chatfenster kurz, schreibt den Text rein, scrollt nach unten und sperrt es wieder.
        self.chat.configure(state=tk.NORMAL)
        self.chat.insert(tk.END, text)
        self.chat.see(tk.END)
        self.chat.configure(state=tk.DISABLED)

    def _send(self, _event: Optional[tk.Event] = None) -> None:
        # Wird ausgeführt, wenn der Nutzer auf Senden oder Enter drückt.
        
        # Holt sich den Text aus dem Eingabefeld und entfernt Leerzeichen am Anfang/Ende.
        text: str = self.entry.get().strip()
        if not text:
            return # Bricht ab, wenn gar kein Text eingegeben wurde.
            
        # Macht das Eingabefeld wieder leer.
        self.entry.delete(0, tk.END)
        
        # Deaktiviert den Button und schreibt einen Platzhalter ("Guide: ...") in den Chat.
        self.send_btn.configure(state=tk.DISABLED)
        self._write(f"Du: {text}\nGuide: …\n")
        
        # Startet die Anfrage an die KI im Hintergrund, damit das Fenster nicht einfriert.
        threading.Thread(target=self._ask, args=(text,), daemon=True).start()

    def _load_model(self) -> None:
        # Diese Funktion lädt das KI-Modell herunter und speichert es in den Arbeitsspeicher.
        try:
            tok = AutoTokenizer.from_pretrained(MODEL_ID)
            mdl = AutoModelForCausalLM.from_pretrained(
                MODEL_ID,
                device_map="auto",
                torch_dtype=torch.float16 if torch.backends.mps.is_available() else torch.float32,
            )
            self.tokenizer = tok
            self.model = mdl
            # Wenn das Modell fertig geladen ist, gibt es dem Hauptfenster Bescheid.
            self.root.after(0, self._on_model_ready)
        except Exception as e:
            # Falls etwas schiefgeht, wird der Fehler in den Chat geschrieben.
            self.root.after(0, self._write, f"[Ladefehler: {e}]\n")

    def _on_model_ready(self) -> None:
        # Wird aufgerufen, wenn die KI einsatzbereit ist.
        # Informiert den Nutzer und schaltet den Eingabebereich frei.
        self._write("Modell geladen! Stell deine Frage.\n\n")
        self.send_btn.configure(state=tk.NORMAL)
        self.entry.focus()

    def _ask(self, text: str) -> None:
        # Die Hauptfunktion der KI. Nimmt die Frage entgegen und berechnet die Antwort.
        try:
            # Baut den Text genauso zusammen, wie die KI ihn erwartet (inklusive der strengen Regeln).
            prompt: str = f"<|system|>\n{SYSTEM_PROMPT}</s>\n<|user|>\n{text}</s>\n<|assistant|>\n"
            
            # Wandelt den Text in Zahlen um, die die KI versteht.
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)
            
            # Lässt die KI die Antwort generieren.
            # "temperature=0.01" zwingt die KI, extrem sachlich zu sein und nicht herumzufantasieren.
            output = self.model.generate(
                **inputs, 
                max_new_tokens=150,  
                temperature=0.01,    
                do_sample=False,     
                repetition_penalty=1.2 
            )
            
            # Übersetzt die Zahlen-Antwort der KI zurück in lesbaren Text.
            answer: str = self.tokenizer.decode(output[0], skip_special_tokens=True)
            
            # Die folgenden Zeilen putzen die Antwort und schneiden Müll weg.
            # Sie stellen sicher, dass nur der Satz des Assistenten übrig bleibt.
            if "<|assistant|>" in answer:
                answer = answer.split("<|assistant|>")[-1].strip()
            else:
                answer = answer.split("Assistant:")[-1].strip()
            
            answer = answer.replace("<sep>", "").replace("</sep>", "")
            if "In German:" in answer:
                answer = answer.split("In German:")[-1].strip()
                
            # Schneidet alles nach der ersten Textzeile ab, damit die Antwort kurz bleibt.
            answer = answer.split('\n')[0].strip()
                
        except Exception as e:
            answer = f"[Fehler: {e}]"
            
        # Schickt die fertige Antwort an die Anzeige-Funktion im Hauptfenster.
        self.root.after(0, self._replace_placeholder, answer)

    def _replace_placeholder(self, answer: str) -> None:
        # Tauscht den "Guide: ..."-Platzhalter gegen die echte KI-Antwort aus.
        self.chat.configure(state=tk.NORMAL)
        
        # Sucht exakt nach den Platzhalter-Punkten im Textfeld und löscht sie.
        pos: str = self.chat.search("Guide: …", "1.0", tk.END)
        if pos:
            self.chat.delete(pos, tk.END)
            
        # Fügt stattdessen die echte Antwort ein.
        self.chat.insert(tk.END, f"Guide: {answer}\n\n")
        self.chat.see(tk.END)
        
        # Sperrt das Textfeld wieder und aktiviert den Senden-Button für die nächste Frage.
        self.chat.configure(state=tk.DISABLED)
        self.send_btn.configure(state=tk.NORMAL)


# --- 5. STARTPUNKT DES PROGRAMMS ---

if __name__ == "__main__":
    # Erstellt das leere Betriebssystem-Fenster.
    app_root = tk.Tk()
    # Lädt unsere programmierte App in dieses Fenster.
    jack_tramiel_app = App(app_root)
    # Startet die Dauerschleife, damit das Fenster offen bleibt und auf Klicks reagiert.
    app_root.mainloop()