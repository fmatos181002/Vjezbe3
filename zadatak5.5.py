import asyncio
import time

MAKS_POKUSAJA = 3
TIMEOUT = 0.3          # koliko klijent čeka na odgovor pri svakom pokušaju
POCETNA_ODGODA = 0.5   # čekanje prije drugog pokušaja


trajanja = [0.8, 0.6, 0.1]


async def dohvati_brzinu(pokusaj):
    await asyncio.sleep(trajanja[pokusaj - 1])  
    return 54


async def dohvati_s_ponavljanjem():
    odgoda = POCETNA_ODGODA
    for pokusaj in range(1, MAKS_POKUSAJA + 1):
        try:
            brzina = await asyncio.wait_for(dohvati_brzinu(pokusaj), timeout=TIMEOUT)
            print(f"Pokušaj {pokusaj}: uspjeh, brzina {brzina} km/h")
            return brzina
        except asyncio.TimeoutError:
            print(f"Pokušaj {pokusaj}: isteklo vrijeme")
            if pokusaj < MAKS_POKUSAJA:
                print(f"  Čekam {odgoda} s prije sljedećeg pokušaja...")
                await asyncio.sleep(odgoda)
                odgoda *= 2  # udvostručenje odgode

    print("Neuspjeh: kamera nije odgovorila ni u jednom pokušaju.")
    return None


async def main():
    global trajanja

    print("--- Slučaj 1: treći pokušaj uspijeva ---")
    trajanja = [0.8, 0.6, 0.1]
    start = time.perf_counter()
    await dohvati_s_ponavljanjem()
    print(f"Ukupno trajanje: {time.perf_counter() - start:.2f} s\n")

    print("--- Slučaj 2: treći pokušaj traje 0,8 s ---")
    trajanja = [0.8, 0.6, 0.8]
    start = time.perf_counter()
    await dohvati_s_ponavljanjem()
    print(f"Ukupno trajanje: {time.perf_counter() - start:.2f} s")


asyncio.run(main())

# Odgovor na 3. pitanje:
# U drugom slučaju klijent je poslao 3 zahtjeva (najviše  dopušteno),
# a između pokušaja čekao je 2 puta: 0,5 s prije drugog i 1 s prije trećeg.
# sljedećeg pokušaja za koji bi čekanje imalo smisla.ukupno trajanje: 3 * 0,3 s (isteci) + 0,5 s + 1 s (odgode) = 2,4 s.