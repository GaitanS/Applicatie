# Work Instructions Generator - Specificații Aplicație

## Descriere Generală

Aplicație desktop pentru generarea de Work Instructions (Instrucțiuni de Lucru) pentru operatori industriali, folosind un template Excel prestabilit. Aplicația permite adăugarea facilă a pașilor de lucru cu imagini asociate și generează automat un fișier Excel formatat conform standardelor companiei.

## Structura Template Excel

### Sheet-uri
1. **WI** (Work Instructions) - Sheet-ul principal cu instrucțiunile
2. **Istoric revizii** - Gestionarea versiunilor și modificărilor

### Câmpuri Header (Sheet WI)
```
Rând 1: Nr. referinta produs finit: [xxxx-xxx/xxxx]
Rând 2: Nr. echipament: [xxxxxxx]
Rând 3: Operatie: [nume operație]
Rând 4: Siguranta: [informații siguranță]
Rând 5: PASII PRINCIPALI (CE FACEM?)
```

### Structura Pașilor de Lucru
Fiecare pas conține:
- **Număr pas** (numerotare automată: 1, 2, 3, etc.)
- **Descriere pas** (text detaliat al acțiunii)
- **Imagine** (poză ilustrativă pentru pas)
- **Observații/Note** (opțional)

## Cerințe Funcționale

### 1. Configurare Inițială
- **Locație template**: Utilizatorul setează o dată path-ul către fișierul template Excel
- **Salvare configurație**: Path-ul se salvează în settings/config pentru utilizări viitoare
- **Validare template**: Verificare că fișierul template există și are structura corectă

### 2. Interfață Utilizator

#### Secțiunea: Informații Generale
Câmpuri de completat:
- Nr. referință produs finit (text input)
- Nr. echipament (text input)
- Operație (text input)
- Siguranță (text area)

#### Secțiunea: Mod de Lucru - Adăugare Pași
Pentru fiecare pas:
- **Buton "Adaugă Pas Nou"**
- **Card pas** cu:
  - Număr pas (auto-generat, non-editable)
  - Text descriere (text area, minim 20 caractere)
  - Upload imagine (formatte acceptate: JPG, PNG, JPEG)
  - Preview imagine încărcată
  - Observații (text area opțional)
  - Butoane: "Șterge pas", "Mutare sus", "Mutare jos"

#### Secțiunea: Preview & Export
- **Preview live**: Afișare tabel cu toți pașii adăugați
- **Validare**: Verificare că toate câmpurile obligatorii sunt completate
- **Buton "Generează WI"**: Creează fișierul Excel final

### 3. Funcționalități Specifice

#### Gestionare Pași
- **Adăugare**: Pași noi se adaugă la final cu numerotare automată
- **Reordonare**: Mutare pas sus/jos cu re-numerotare automată
- **Ștergere**: Eliminare pas cu re-numerotare automată a pașilor rămași
- **Editare**: Modificare text și imagine oricând înainte de generare

#### Gestionare Imagini
- **Upload**: Drag & drop sau click pentru selectare
- **Validare**: 
  - Formatte: JPG, PNG, JPEG
  - Dimensiune maximă: 5MB
  - Rezoluție recomandată: 1920x1080 sau mai mică
- **Preview**: Thumbnail în card-ul pasului
- **Compresie**: Opțional, reducere dimensiune pentru fișier final mai mic
- **Inserare în Excel**: Imaginile se inserează în celule adiacente descrierii

#### Generare Fișier Excel

**Proces:**
1. Se citește template-ul original
2. Se completează header-ul cu informațiile generale
3. Se adaugă pașii în secțiunea "Mod de Lucru":
   - Fiecare pas ocupă X rânduri (în funcție de înălțimea imaginii)
   - Coloane: Nr. Pas | Descriere | Imagine | Observații
4. Se inserează imaginile în celulele corespunzătoare
5. Se păstrează formatarea originală (culori, borduri, fonturi)
6. Se salvează cu numele: `[NrEchipament]_WI_[Operatie]_[Data].xlsx`

**Exemplu nume fișier:**
```
01_WI_LTM_sensor_OP40_insurubare_2025-10-16.xlsx
```

### 4. Validări și Erori

#### Validări Obligatorii
- Nr. referință produs finit: Nu poate fi gol
- Nr. echipament: Nu poate fi gol
- Operație: Nu poate fi gol
- Minim 1 pas adăugat
- Fiecare pas trebuie să aibă descriere și imagine

#### Mesaje de Eroare
- "Template-ul nu a fost găsit la locația specificată"
- "Completează toate câmpurile obligatorii marcate cu *"
- "Adaugă cel puțin un pas de lucru"
- "Pasul [X] nu are imagine încărcată"
- "Imaginea este prea mare. Dimensiune maximă: 5MB"

### 5. Caracteristici Suplimentare

#### Salvare Draft
- **Auto-save**: Salvare automată la fiecare 30 secunde în local storage
- **Recuperare**: La deschiderea aplicației, întreabă dacă se dorește continuarea unui draft existent
- **Clear draft**: Buton pentru ștergere draft și pornire de la zero

#### Export/Import
- **Export JSON**: Salvare configurație pași pentru backup
- **Import JSON**: Încărcare configurație salvată anterior

#### Istoric Revizii (Sheet 2)
- Completare automată cu:
  - Data generării
  - Versiune (V01, V02, etc.)
  - Modificări efectuate
  - Autor (numele utilizatorului din sistem)

## Specificații Tehnice

### Stack Recomandat

#### Varianta 1: Electron + React
```
- Frontend: React + TypeScript
- Desktop Framework: Electron
- Excel Processing: SheetJS (xlsx)
- Image Processing: sharp sau jimp
- UI Components: Material-UI sau Ant Design
- State Management: React Context / Redux
```

#### Varianta 2: Tauri + React
```
- Frontend: React + TypeScript
- Desktop Framework: Tauri (mai lightweight)
- Excel Processing: SheetJS (xlsx)
- Image Processing: Rust backend
- UI Components: Shadcn/ui sau Material-UI
```

#### Varianta 3: Python Desktop
```
- Framework: PyQt6 / PySide6
- Excel: openpyxl
- Image: Pillow
- Packaging: PyInstaller
```

### Structura Proiectului (React/Electron)

```
work-instructions-generator/
├── src/
│   ├── components/
│   │   ├── Header.tsx
│   │   ├── GeneralInfo.tsx
│   │   ├── StepCard.tsx
│   │   ├── StepList.tsx
│   │   ├── Preview.tsx
│   │   └── ExportButton.tsx
│   ├── services/
│   │   ├── excelService.ts
│   │   ├── imageService.ts
│   │   └── storageService.ts
│   ├── types/
│   │   └── workInstruction.ts
│   ├── utils/
│   │   ├── validators.ts
│   │   └── fileHelpers.ts
│   └── App.tsx
├── public/
│   └── template/
│       └── WI_template.xlsx
└── package.json
```

### Modele de Date

```typescript
interface GeneralInfo {
  productReference: string;
  equipmentNumber: string;
  operation: string;
  safety: string;
}

interface Step {
  id: string;
  number: number;
  description: string;
  image: File | null;
  imagePreview: string | null;
  notes?: string;
}

interface WorkInstruction {
  generalInfo: GeneralInfo;
  steps: Step[];
  createdAt: Date;
  version: string;
}
```

### Funcții Principale

```typescript
// Excel Service
async function loadTemplate(path: string): Promise<Workbook>
async function populateTemplate(workbook: Workbook, data: WorkInstruction): Promise<Workbook>
async function insertImage(worksheet: Worksheet, image: File, cell: string): Promise<void>
async function saveWorkbook(workbook: Workbook, filename: string): Promise<string>

// Image Service
async function compressImage(file: File, maxSize: number): Promise<File>
async function validateImage(file: File): Promise<boolean>
function getImageDimensions(file: File): Promise<{width: number, height: number}>

// Storage Service
function saveDraft(data: WorkInstruction): void
function loadDraft(): WorkInstruction | null
function clearDraft(): void
```

## Flow-ul Aplicației

```
1. START
   ↓
2. Verificare template în config
   ↓
3. Dacă nu există → Cerere setare locație template
   ↓
4. Dacă există draft → Întrebare continuare sau start nou
   ↓
5. Completare Informații Generale
   ↓
6. Adăugare Pași (loop)
   ├─ Adaugă pas nou
   ├─ Completează descriere
   ├─ Upload imagine
   ├─ Preview pas
   └─ Reordonare/Ștergere după necesitate
   ↓
7. Preview complet
   ↓
8. Validare toate câmpurile
   ↓
9. Click "Generează WI"
   ↓
10. Procesare:
    ├─ Citire template
    ├─ Completare date
    ├─ Inserare imagini
    └─ Salvare fișier
    ↓
11. Afișare mesaj succes + locație fișier
    ↓
12. Opțiuni:
    ├─ Deschide fișier
    ├─ Deschide folder
    └─ Creare WI nou
```

## UI/UX Guidelines

### Layout
- **Header**: Logo + Titlu aplicație + Versiune
- **Sidebar**: Navigare între secțiuni (opcional)
- **Main Area**: Conținut activ
- **Footer**: Status + Butoane acțiune

### Design Patterns
- Card-uri pentru fiecare pas (vizibilitate și organizare)
- Drag & drop pentru upload imagini
- Butoane de acțiune vizibile și intuitive
- Feedback vizual la acțiuni (loading, success, error)
- Validare inline (real-time feedback)

### Culori Recomandate (Industrial Theme)
```
Primary: #1976D2 (albastru industrial)
Secondary: #F57C00 (portocaliu siguranță)
Success: #388E3C (verde)
Error: #D32F2F (roșu)
Background: #F5F5F5 (gri deschis)
Text: #212121 (aproape negru)
```

## Considerații Speciale

### Performance
- Lazy loading pentru preview imagini
- Compresie imagini înainte de inserare în Excel
- Debounce pentru auto-save
- Worker threads pentru procesare Excel (dacă e cazul)

### Securitate
- Validare tip fișiere (magic numbers, nu doar extensie)
- Sanitizare input text
- Limitare dimensiune fișiere

### Compatibilitate Excel
- Păstrare formatare originală (stiluri, culori, borduri)
- Testare cu Excel, LibreOffice, Google Sheets
- Verificare funcționare pe Windows, Mac, Linux

### Localizare
- Interfață în limba română
- Format dată: DD.MM.YYYY
- Separatori numerici conform standard RO

## Testare

### Scenarii de Test
1. ✅ Upload template valid
2. ✅ Completare câmpuri generale
3. ✅ Adăugare 1 pas
4. ✅ Adăugare 10+ pași
5. ✅ Reordonare pași
6. ✅ Ștergere pași
7. ✅ Upload imagini diverse formate/dimensiuni
8. ✅ Generare fișier Excel
9. ✅ Salvare și recuperare draft
10. ✅ Validări erori

### Test Cases pentru Imagini
- JPG, PNG, JPEG (valid)
- BMP, GIF, WEBP (invalid)
- Imagine < 100KB
- Imagine 2-5MB
- Imagine > 5MB (reject)
- Rezoluții: 640x480, 1920x1080, 4K

## Documentație Utilizator

### Quick Start Guide
1. Prima rulare: Setează locația template-ului
2. Completează informațiile generale
3. Adaugă pași folosind butonul "+"
4. Pentru fiecare pas: scrie descrierea și încarcă imaginea
5. Verifică preview-ul
6. Click "Generează WI"
7. Fișierul se salvează în folder "Output"

### FAQ
**Î: Cum modific locația template-ului?**
R: Mergi în Settings → Template Location → Browse

**Î: Pot salva progresul și continua mai târziu?**
R: Da, aplicația salvează automat draft-ul la fiecare 30 secunde.

**Î: Ce dimensiune pot avea imaginile?**
R: Maximum 5MB per imagine. Recomandat: sub 2MB.

**Î: Cum șters un pas adăugat din greșeală?**
R: Click pe iconița de "Șterge" din colțul card-ului pasului.

## Roadmap Viitor (Opțional)

### v2.0
- Import WI existent pentru editare
- Template-uri multiple (pentru operații diferite)
- Export PDF direct din aplicație
- OCR pentru imagini cu text

### v3.0
- Cloud sync pentru draft-uri
- Colaborare multi-user
- Bibliotecă de imagini reutilizabile
- AI pentru generare descrieri din imagini

---

## Prompt pentru Implementare

**Cerință:** Creează o aplicație desktop pentru generarea de Work Instructions folosind specificațiile de mai sus.

**Prioritizează:**
1. Funcționalitate core (adăugare pași + imagini + export Excel)
2. UI intuitiv și ușor de folosit
3. Validări robuste
4. Performanță bună la procesarea imaginilor

**Tehnologii preferate:** [Alege din variantele de mai sus]

**Timeline estimat:** [Specifică dacă e relevant]

Începe cu un MVP funcțional care acoperă flow-ul principal, apoi iterează cu features suplimentare.