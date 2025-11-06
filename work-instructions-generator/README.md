# Generator Work Instructions

Aplicație desktop pentru generarea de instrucțiuni de lucru (Work Instructions) în format Excel cu imagini și măsuri de siguranță.

## Caracteristici

- ✅ Interfață grafică intuitivă construită cu PyQt6
- ✅ Gestionarea informațiilor generale (produs, echipament, operație, siguranță)
- ✅ Adăugare, editare, ștergere și reordonare pași
- ✅ Încărcare și previzualizare imagini pentru fiecare pas
- ✅ Auto-salvare automată la fiecare 30 secunde
- ✅ Recuperare draft la pornire
- ✅ Generare fișier Excel pe bază de template
- ✅ Validare date înainte de generare
- ✅ Configurare template Excel personalizat

## Instalare

### Cerințe

- Python 3.8 sau mai recent
- pip (managerul de pachete Python)

### Pași de instalare

1. **Clonați sau descărcați proiectul**

2. **Instalați dependențele**

```bash
pip install -r requirements.txt
```

Dependențele includ:
- PyQt6 - Framework UI
- openpyxl - Manipulare fișiere Excel
- Pillow - Procesare imagini

## Utilizare

### Pornire aplicație

```bash
python main.py
```

### Configurare inițială

1. **Configurați template-ul Excel**:
   - Mergeți la `Setări > Configurare Template`
   - Selectați fișierul template Excel (`.xlsx`)
   - Template-ul trebuie să conțină celulele:
     - B2: Referință Produs
     - B3: Număr Echipament
     - B4: Operație
     - B5: Siguranță
     - B6: Data
     - B7: Versiune
     - De la A10: Pași (Coloana A: Număr, B: Descriere, C: Note, D: Imagine)

2. **Ajustați intervalul de auto-salvare** (opțional):
   - Implicit: 30 secunde
   - Modificabil în `Setări`

### Creare Work Instruction

1. **Completați informațiile generale**:
   - Referință Produs (obligatoriu)
   - Număr Echipament (obligatoriu)
   - Operație (obligatorie)
   - Măsuri de siguranță (opțional)

2. **Adăugați pași**:
   - Apăsați `➕ Adaugă Pas`
   - Completați descrierea pasului (obligatoriu)
   - Adăugați imagine (opțional): click pe `📁 Selectează`
   - Adăugați note suplimentare (opțional)

3. **Organizați pașii**:
   - Mutați pașii sus/jos cu butoanele ↑/↓
   - Ștergeți pași cu butonul 🗑

4. **Previzualizare** (opțional):
   - Click pe `👁 Previzualizare` pentru a vedea un rezumat

5. **Generați Work Instruction**:
   - Click pe `✅ Generează Work Instruction`
   - Alegeți locația de salvare
   - Fișierul Excel se va genera automat

### Funcționalități suplimentare

- **Auto-salvare**: Lucrarea este salvată automat la fiecare 30 secunde
- **Recuperare draft**: La pornire, dacă există un draft, veți fi întrebat dacă doriți să îl recuperați
- **Salvare manuală draft**: `Fișier > Salvează Draft` (Ctrl+S)
- **Document nou**: `Fișier > Nou` (Ctrl+N)
- **Resetare formular**: Butonul `🔄 Resetează`

## Structura proiectului

```
work-instructions-generator/
├── main.py                 # Punct de intrare aplicație
├── requirements.txt        # Dependențe Python
├── README.md              # Documentație
├── data/                  # Date aplicație
│   └── config.json        # Configurare (generat automat)
├── drafts/                # Draft-uri salvate
│   └── autosave.json      # Auto-salvare (generat automat)
└── src/
    ├── models/            # Modele de date
    │   └── work_instruction.py
    ├── services/          # Servicii business logic
    │   ├── config_service.py
    │   ├── draft_service.py
    │   └── excel_service.py
    └── ui/                # Interfață utilizator
        ├── main_window.py
        ├── step_widget.py
        └── dialogs.py
```

## Template Excel

Template-ul Excel are următoarea structură:

- **Celule informații generale**: B2-B7 (Produs, Echipament, Operație, Siguranță, Dată, Versiune)
- **Secțiune "Mod de lucru"**: începe de la rândul 112
- **Fiecare pas ocupă 16 rânduri** cu următoarea structură:
  - **Pas 1**: Rânduri 116-131
    - Imagine: A116:L128 (zonă merged pentru imagine)
    - Descriere: A129:L131 (ex: "1. Se preia piesa din raft")
    - Puncte cheie: M116:X131 (coloane pentru "CUM FACEM?")
    - Efecte neconformitate: Y116:AD131
  - **Pas 2**: Rânduri 132-147 (aceeași structură)
  - **Pas 3+**: Se inserează automat câte 16 rânduri pentru fiecare pas adițional
- **Secțiune "Schimbare referință"**: Rând 148 (se împinge automat mai jos când sunt mai mulți pași)

**Important**: Aplicația **duplică automat** structura pașilor când adaugi mai mult de 2 pași, păstrând toate celulele îmbinate și formatarea.

Puteți folosi template-ul furnizat `WI_Vxx_Denumire proiect_Operatie1.xlsx` ca bază.

## Depanare

### Aplicația nu pornește

- Verificați că ați instalat Python 3.8+: `python --version`
- Reinstalați dependențele: `pip install -r requirements.txt --force-reinstall`

### Eroare la generare Excel

- Verificați că template-ul este configurat corect
- Asigurați-vă că template-ul nu este deschis în Excel
- Verificați că aveți permisiuni de scriere în directorul de destinație

### Imaginile nu apar în Excel

- Verificați că imaginile sunt în format suportat (PNG, JPG, JPEG, BMP, GIF)
- Asigurați-vă că fișierele imagine există și sunt accesibile
- Verificați că template-ul are spațiu suficient în coloana D

## Licență

Acest proiect este dezvoltat pentru uz intern industrial.

## Suport

Pentru probleme sau sugestii, contactați echipa de development.
