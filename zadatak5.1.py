import asyncio
import time


async def posalji_zahtjev(kamera_id, trajanje):
    print(f"Šaljem zahtjev kameri {kamera_id}...")
    await asyncio.sleep(trajanje)  # simulacija čekanja odgovora
    print(f"Primljen odgovor od kamere {kamera_id}")
    return kamera_id


async def main():
    kamere = [(1, 3), (2, 1), (3, 2)]  # (kamera_id, trajanje)

    # 1) Sekvencijalno izvođenje
    print("--- Sekvencijalno ---")
    start = time.perf_counter()
    rezultati_seq = []
    for kamera_id, trajanje in kamere:
        rezultat = await posalji_zahtjev(kamera_id, trajanje)
        rezultati_seq.append(rezultat)
    kraj = time.perf_counter()
    print(f"Rezultati: {rezultati_seq}")
    print(f"Trajanje: {kraj - start:.2f} s\n")

    # 2) Konkurentno izvođenje
    print("--- Konkurentno ---")
    start = time.perf_counter()
    rezultati_kon = await asyncio.gather(
        *(posalji_zahtjev(kamera_id, trajanje) for kamera_id, trajanje in kamere)
    )
    kraj = time.perf_counter()
    print(f"Rezultati: {rezultati_kon}")
    print(f"Trajanje: {kraj - start:.2f} s")


asyncio.run(main())

#Kad šaljemo zahtjev sve kamere krenu s radom istovremeno, prvi odgovor je od kamere 2 jer joj treba najmanje sekundi, 
# zatim kamera 3 pa kamera 1. gather nam vrača rezultate redom (1,2,3) jer uvijek reda kako smo poslali zahtjev, a ne kako su stigli. Tako znamo koji rezultat pripada kojoj kameri.