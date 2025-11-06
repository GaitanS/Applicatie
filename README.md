# Work Instructions Web Application

Aplicație web Django pentru crearea și gestionarea instrucțiunilor de lucru cu sistem de adnotare canvas pentru imagini.

## Caracteristici Principale

- **Editor de instrucțiuni de lucru** - Sistem complet de creare și editare
- **Canvas cu instrumente de desenare** - 7 instrumente: selectare, stilou, linie, săgeată, cerc, dreptunghi, text
- **Sistem de adnotare imagini** - Salvare/încărcare cu Fabric.js 5.3.0
- **SPA multi-pagină** - Dashboard, Calendar, Work Instructions, To-Do
- **Generare Excel** - Export cu imagini adnotate
- **Drag-and-drop** - Reordonare pași cu SortableJS
- **Undo/Redo** - Ctrl+Z / Ctrl+Y pentru operații canvas
- **Responsive UI** - Bare laterale pliabile
- **Ghid contextual** - Tururi ghidate cu Intro.js
- **Localizare română** - Interface complet în română

## Stack Tehnologic

- **Backend**: Django 5.2.6, Python 3.13
- **Frontend**: Vanilla JS, Fabric.js, SortableJS, Flatpickr, Intro.js
- **Bază de date**: SQLite
- **Styling**: CSS personalizat cu temă dark

## Instalare și Rulare

### Cerințe Preliminare

- Python 3.13 (inclus în `work-instructions-django-env/`)
- Windows OS

### Pași de Instalare

1. **Asigurați-vă că aveți environment-ul Python**
   - Folderul `work-instructions-django-env/` conține toate dependențele necesare

2. **Rulați aplicația**
   - Dublu-click pe `run.bat`
   - SAU
   - Deschideți Command Prompt și executați:
     ```batch
     run.bat
     ```

3. **Accesați aplicația**
   - Deschideți browser-ul la: http://127.0.0.1:8000

### Oprirea Aplicației

- În fereastra Command Prompt, apăsați `Ctrl+C`
- Sau închideți fereastra

## Structură Proiect

```
.
├── run.bat                           # Script de pornire aplicație
├── wi_app_prompt.md                  # Documentație design aplicație
├── README.md                         # Acest fișier
├── work_instructions_web/            # Aplicația Django principală
│   ├── manage.py                    # Script management Django
│   ├── db.sqlite3                   # Bază de date SQLite
│   ├── instructions/                # App-ul principal
│   │   ├── views.py                # Views Django
│   │   ├── urls.py                 # URL routing
│   │   ├── work_instruction.py     # Modele de date
│   │   ├── services/               # Servicii business logic
│   │   │   ├── draft_service.py   # Gestionare drafturi
│   │   │   └── excel_service.py   # Generare Excel
│   │   └── templates/              # Template-uri HTML
│   │       └── instructions/
│   │           └── index.html      # Template principal SPA
│   ├── media/                      # Fișiere media încărcate
│   │   └── examples/              # Fișiere exemplu
│   ├── static/                     # Fișiere statice (CSS, JS)
│   └── work_instructions_web/      # Configurare Django
│       ├── settings.py
│       └── urls.py
└── work-instructions-django-env/    # Virtual environment Python
    └── Scripts/
        └── python.exe              # Interpreter Python 3.13
```

## Utilizare

### Creare Instrucțiune de Lucru

1. Accesați pagina "Work Instructions"
2. Completați informațiile generale (referință produs, echipament, operație)
3. Adăugați pași noi folosind butonul "+"
4. Pentru fiecare pas:
   - Descriere (CE FACEM?)
   - Puncte cheie (CUM FACEM?)
   - Efect neconformitate
   - Încărcare imagine (opțional)

### Adnotare Imagini

1. Încărcați o imagine pentru un pas
2. Selectați un instrument de desenare din toolbar
3. Desenați pe canvas:
   - **Selectare** - Mutați/redimensionați/ștergeți obiecte
   - **Stilou** - Desenare liberă
   - **Linie** - Linii drepte
   - **Săgeată** - Săgeți pentru indicații
   - **Cerc** - Cercuri și elipse
   - **Dreptunghi** - Dreptunghiuri
   - **Text** - Adăugare text
4. Utilizați Undo (Ctrl+Z) / Redo (Ctrl+Y) pentru corectări
5. Zoom în/out pentru detalii

### Generare Excel

1. Completați toate informațiile obligatorii
2. Click pe butonul "Generate Excel"
3. Fișierul va fi descărcat automat cu toate adnotările

## Depanare

### Aplicația nu pornește

- Verificați că folderul `work-instructions-django-env/` există
- Verificați că portul 8000 nu este ocupat
- Rulați manual:
  ```batch
  work-instructions-django-env\Scripts\activate.bat
  cd work_instructions_web
  python manage.py runserver
  ```

### Eroare la încărcare imagini

- Verificați că folderul `work_instructions_web/media/` există
- Verificați permisiunile de scriere

### Tool-urile canvas nu funcționează

- Ștergeți cache-ul browser-ului (Ctrl+Shift+Del)
- Verificați consola browser pentru erori JavaScript
- Încercați un browser diferit (Chrome, Firefox, Edge)

## Licență

Aplicație internă - Toate drepturile rezervate.

## Contact

Pentru probleme sau întrebări, contactați echipa de dezvoltare.
