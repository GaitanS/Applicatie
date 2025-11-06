# Instrucțiuni de testare

## Pași pentru testare:

1. **Pornește aplicația**:
   ```bash
   cd "c:\Users\Silviu\Desktop\New folder (7)\work-instructions-generator"
   python main.py
   ```

2. **Configurează template-ul** (dacă nu e deja configurat):
   - Meniu: `Setări > Configurare Template`
   - Selectează: `c:\Users\Silviu\Desktop\New folder (7)\WI_Vxx_Denumire proiect_Operatie1.xlsx`
   - Click `Salvează`

3. **Creează un test cu 3 pași**:
   - Completează informații generale:
     - Referință Produs: `TEST-001`
     - Număr Echipament: `EQ-123`
     - Operație: `Test cu 3 pași`
   - Adaugă Pas 1:
     - Descriere: `Primul pas de test`
     - Note: `Note pentru pas 1`
     - (opțional) adaugă o imagine
   - Adaugă Pas 2:
     - Descriere: `Al doilea pas de test`
     - Note: `Note pentru pas 2`
   - Adaugă Pas 3:
     - Descriere: `Al treilea pas de test`
     - Note: `Note pentru pas 3`

4. **Generează Excel**:
   - Click pe `✅ Generează Work Instruction`
   - Salvează fișierul (ex: `test_3_pasi.xlsx`)

5. **Verifică rezultatul în Excel**:
   - Deschide fișierul generat
   - Verifică că:
     - ✅ Pas 1 este la rândurile 116-131
     - ✅ Pas 2 este la rândurile 132-147
     - ✅ Pas 3 este la rândurile 148-163 (NOU INSERAT!)
     - ✅ "Schimbare referință" este acum la rând 164 (împins în jos)
     - ✅ Pas 3 are toate celulele îmbinate corect (imagine, descriere, puncte cheie)
     - ✅ Toate formatările (culori, borduri) sunt copiate corect

## Ce ar trebui să vezi:

**ÎNAINTE (template original):**
```
112: Mod de lucru
113-115: Header (PASII PRINCIPALI | PUNCTE CHEIE | EFECTUL)
116-131: Pas 1
132-147: Pas 2
148: Schimbare referința
```

**DUPĂ (cu 3 pași):**
```
112: Mod de lucru
113-115: Header (PASII PRINCIPALI | PUNCTE CHEIE | EFECTUL)
116-131: Pas 1
132-147: Pas 2
148-163: Pas 3 (NOU - copiat din structura Pas 2)
164: Schimbare referință (ÎMPINS ÎN JOS)
```

## Probleme cunoscute rezolvate:

- ✅ Celulele îmbinate sunt acum copiate corect
- ✅ "Schimbare referință" este împins în jos automat
- ✅ Formatarea (culori, borduri, fonturi) este păstrată
- ✅ Nu se mai suprascrie secțiunea "Schimbare referință"
