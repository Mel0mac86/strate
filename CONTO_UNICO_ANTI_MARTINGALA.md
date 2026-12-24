# Conto unico da 50 € con anti-martingala

**Strategia:** RSI(2) sugli 11 CFD di [CONTO_UNICO.md](CONTO_UNICO.md). **Costi:** spread, slippage e swap inclusi, con lotti minimi, margine ESMA e chiusura forzata.

> Non è una consulenza finanziaria: sono risultati passati di un backtest.

## In breve

- **Nell'ultimo anno sembra funzionare:** con rischio base 1%, da 166,36 € a 183,75 € invece di 75,07 €. Sono però gli strumenti scelti con il senno di poi.
- **Scegliendo gli strumenti a dicembre 2025, con lo stesso 1%, peggiora:** da 25,35 € a 48,26 € invece di 57,13 €. Con base 3% finiscono sopra la standard (che scende a 41 €), ma tutte subiscono la chiusura forzata.
- **Negli anni passati non aggiunge nulla:** il risultato tipico è più basso e la chiusura forzata passa da 0% a 12%–24% dei conti.

## Regole provate

| Regola | Come funziona |
|---|---|
| Standard | rischio sempre uguale, in % del conto |
| Paroli | raddoppia dopo ogni vincita, torna a 1x dopo 3 vincite di fila o dopo una perdita |
| Progressiva | ×1,5 dopo ogni vincita (max 3x), torna a 1x dopo una perdita |
| Completa | ×1,5 dopo una vincita, ×0,5 dopo una perdita (fra 0,25x e 3x) |
| Difensiva | dimezza dopo ogni perdita (min 0,25x), torna a 1x dopo una vincita |
| Curva del conto | 1,5x se il conto è sopra la sua media di 20 giorni, 0,5x se è sotto |

La serie di vincite è una sola per tutto il conto e conta i trade già chiusi.

## Rischio base 1% a trade

| Regola | Ultimo anno, 11 CFD (senno di poi) | Calo max | Ultimo anno, 14 CFD scelti a dicembre 2025 | Calo max | 3 anni, 11 CFD | Calo max |
|---|---|---|---|---|---|---|
| Standard | **75,07 €** | −5,0% | **57,13 €** | −14,9% | 80,74 € | −28,3% |
| Paroli | **166,36 €** | −37,9% | **25,35 €** (chiusura forzata) | −68,9% | 224,19 € | −35,5% |
| Progressiva | **183,75 €** | −27,1% | **48,26 €** | −57,5% | 198,23 € | −56,7% |
| Completa | **179,39 €** | −30,1% | **29,69 €** (chiusura forzata) | −67,9% | 177,27 € | −44,5% |
| Difensiva | **72,94 €** | −5,4% | **56,92 €** | −17,1% | 87,55 € | −15,8% |
| Curva del conto | **79,89 €** | −14,9% | **57,93 €** | −9,9% | 78,29 € | −25,2% |

72 conti da 50 € di un anno, uno ogni 3 mesi dal 2005 al 2022, sugli 11 CFD:

| Regola | Capitale mediano | Medio | Peggiore | Migliore | In perdita | Con chiusura forzata |
|---|---|---|---|---|---|---|
| Standard | **53,96 €** | 54,26 € | 28,99 € | 86,26 € | 38% | 0% |
| Paroli | **50,80 €** | 52,84 € | 2,98 € | 122,61 € | 46% | 24% |
| Progressiva | **50,24 €** | 54,01 € | 11,20 € | 138,58 € | 49% | 24% |
| Completa | **49,76 €** | 54,38 € | 16,90 € | 148,40 € | 51% | 12% |
| Difensiva | **53,01 €** | 53,06 € | 30,72 € | 81,60 € | 36% | 0% |
| Curva del conto | **52,22 €** | 52,29 € | 14,26 € | 89,32 € | 42% | 6% |

## Rischio base 3% a trade

| Regola | Ultimo anno, 11 CFD (senno di poi) | Calo max | Ultimo anno, 14 CFD scelti a dicembre 2025 | Calo max | 3 anni, 11 CFD | Calo max |
|---|---|---|---|---|---|---|
| Standard | **233,80 €** | −29,0% | **41,11 €** (chiusura forzata) | −70,0% | 148,70 € (chiusura forzata) | −82,3% |
| Paroli | **102,97 €** (chiusura forzata) | −58,5% | **48,63 €** (chiusura forzata) | −64,4% | 66,66 € (chiusura forzata) | −82,0% |
| Progressiva | **88,69 €** (chiusura forzata) | −60,0% | **77,50 €** (chiusura forzata) | −69,7% | 41,69 € (chiusura forzata) | −90,6% |
| Completa | **68,17 €** (chiusura forzata) | −58,2% | **77,69 €** (chiusura forzata) | −64,4% | 40,35 € (chiusura forzata) | −66,7% |
| Difensiva | **227,78 €** | −29,5% | **38,53 €** (chiusura forzata) | −67,8% | 371,41 € | −38,7% |
| Curva del conto | **181,83 €** | −41,2% | **90,70 €** | −45,2% | 24,41 € (chiusura forzata) | −82,6% |

72 conti da 50 € di un anno, uno ogni 3 mesi dal 2005 al 2022, sugli 11 CFD:

| Regola | Capitale mediano | Medio | Peggiore | Migliore | In perdita | Con chiusura forzata |
|---|---|---|---|---|---|---|
| Standard | **55,64 €** | 57,86 € | 4,78 € | 166,66 € | 46% | 35% |
| Paroli | **52,99 €** | 69,47 € | 4,93 € | 305,42 € | 49% | 56% |
| Progressiva | **43,65 €** | 58,57 € | 4,78 € | 266,69 € | 54% | 71% |
| Completa | **43,19 €** | 57,63 € | 5,69 € | 288,80 € | 57% | 61% |
| Difensiva | **54,67 €** | 56,54 € | 6,11 € | 164,66 € | 49% | 32% |
| Curva del conto | **50,21 €** | 58,80 € | 5,12 € | 199,58 € | 50% | 40% |

## È merito della regola o del rischio più alto?

RSI(2) vince quasi 7 volte su 10, quindi una regola che alza il rischio dopo le vincite lo tiene alto quasi sempre. Per un confronto giusto ho alzato anche la regola standard allo stesso rischio medio (base 1%, 72 conti dal 2005 al 2022):

| Regola | Rischio medio a trade | Capitale mediano | Standard con lo stesso rischio | Forzate | Standard, forzate |
|---|---|---|---|---|---|
| Paroli | 1,9% | 50,80 € | **55,14 €** | 24% | 17% |
| Progressiva | 2,0% | 50,24 € | **55,18 €** | 24% | 18% |
| Completa | 1,7% | 49,76 € | **54,82 €** | 12% | 10% |

A parità di rischio la regola standard ha un risultato tipico migliore in tutti e tre i casi.

## Le vincite seguono le vincite?

L'anti-martingala può aiutare solo se dopo una vincita è più probabile vincere ancora. Sui trade degli 11 CFD:

| Periodo | Trade | Vince dopo una vincita | Vince dopo una perdita | Differenza significativa? |
|---|---|---|---|---|
| 2005–2023 | 1129 | 69,0% | 69,2% | no |
| Ultimi 3 anni | 297 | 73,1% | 70,7% | no |

Il risultato dell'ultimo trade non dice niente sul prossimo.

## Limiti

- Gli 11 CFD sono scelti sapendo che hanno guadagnato nell'ultimo anno.
- Con 50 € i lotti minimi cambiano quali trade si aprono, quindi un singolo risultato (soprattutto a 3 anni) è molto instabile: contano di più i 72 conti.
- RSI(2) non ha stop, e un moltiplicatore alto proprio prima di un crollo è lo scenario peggiore.

Per riprodurre: `python scripts/conto_unico_anti.py dati/ .` I numeri completi sono in `risultati/conto_unico_anti.csv`.
