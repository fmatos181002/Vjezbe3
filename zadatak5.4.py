import asyncio
import time

BROJ_ZAHTJEVA = 8
TRAJANJE_OBRADE = 1  

aktivni = 0   # koliko je zahtjeva trenutačno u obradi
najvise = 0   # najveći dosegnuti broj aktivnih zahtjeva


async def obradi_zahtjev(broj_zahtjeva, semafor):
    global aktivni, najvise
    async with semafor:  
        aktivni += 1
        najvise = max(najvise, aktivni)
        print(f"Zahtjev {broj_zahtjeva} u obradi (aktivnih: {aktivni})")

        await asyncio.sleep(TRAJANJE_OBRADE)  

        aktivni -= 1
        print(f"Zahtjev {broj_zahtjeva} završen")
    return broj_zahtjeva


async def main():
    global aktivni, najvise

    for ogranicenje in (3, 4):
        aktivni = 0
        najvise = 0
        semafor = asyncio.Semaphore(ogranicenje)

        print(f"--- Ograničenje: {ogranicenje} ---")
        start = time.perf_counter()
        await asyncio.gather(
            *(obradi_zahtjev(i, semafor) for i in range(1, BROJ_ZAHTJEVA + 1))
        )
        trajanje = time.perf_counter() - start

        print(f"Najveći broj aktivnih zahtjeva: {najvise}")
        print(f"Ukupno trajanje: {trajanje:.2f} s\n")


asyncio.run(main())

# Odgovor na 3. pitanje:
# Zahtjevi se obrađuju u "valovima": u svakom valu radi zahtjeva koliko dopušta ograničenje, a svaki val traje jednu obradu.
# Procjena: trajanje = ceil(broj_zahtjeva / ograničenje) * trajanje_obrade
# ograničenje 3: ceil(8 / 3) = 3 vala -> 3 * 1 s = 3 s / ograničenje 4: ceil(8 / 4) = 2 vala -> 2 * 1 s = 2 s