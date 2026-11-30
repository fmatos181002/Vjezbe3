import asyncio


KAMERE = {
    1: (0.2, 48),
    2: (2.0, 65),
    3: (0.1, None),  
    4: (0.4, 52),
}

MAKS_CEKANJE = 1  


async def dohvati_brzinu(kamera_id):
    kasnjenje, brzina = KAMERE[kamera_id]
    await asyncio.sleep(kasnjenje)
    if brzina is None:
        raise ConnectionError("veza s kamerom je prekinuta")
    return brzina


async def obradi_ocitanje(kamera_id):
    try:
        brzina = await asyncio.wait_for(dohvati_brzinu(kamera_id), timeout=MAKS_CEKANJE)
        return kamera_id, brzina, None
    except asyncio.TimeoutError:
        return kamera_id, None, f"isteklo vrijeme (više od {MAKS_CEKANJE} s)"
    except ConnectionError as greska:
        return kamera_id, None, f"greška veze ({greska})"


async def main():
    rezultati = await asyncio.gather(*(obradi_ocitanje(k) for k in KAMERE))

    uspjesne_brzine = []
    for kamera_id, brzina, razlog in rezultati:
        if brzina is not None:
            print(f"Kamera {kamera_id}: {brzina} km/h")
            uspjesne_brzine.append(brzina)
        else:
            print(f"Kamera {kamera_id}: neuspjeh - {razlog}")

    if uspjesne_brzine:
        prosjek = sum(uspjesne_brzine) / len(uspjesne_brzine)
        print(f"\nProsječna brzina: {prosjek:.1f} km/h")
    else:
        print("\nNema uspješnih očitanja, prosječnu brzinu nije moguće izračunati.")


asyncio.run(main())

# Uspješno su očitane kamera 1 i 4, pa je prosjek (48 + 52) / 2 = 50 km/h.
# Ako sve četiri kamere zakasne, lista uspješnih brzina je prazna. Program tada
# ne dijeli s nulom (što bi izazvalo ZeroDivisionError), nego za svaku kameru
# ispisuje da je isteklo vrijeme i na kraju poruku  "Nema uspješnih očitanja, prosječnu brzinu nije moguće izračunati."