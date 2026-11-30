import asyncio
import aiohttp

URL = "https://catfact.ninja/fact"
BROJ_ZAHTJEVA = 8
MAKS_AKTIVNIH = 3
TIMEOUT = 2              
MAKS_POKUSAJA = 3
ODGODE = [0.5, 1]        

# True = provjera sa simulacijom, False = stvarni API
SIMULACIJA = True


broj_poziva = {}  


async def simulirani_dohvat(broj_zahtjeva):
    broj_poziva[broj_zahtjeva] = broj_poziva.get(broj_zahtjeva, 0) + 1
    pokusaj = broj_poziva[broj_zahtjeva]

    if broj_zahtjeva == 2 and pokusaj == 1:
        await asyncio.sleep(3)  # zakasni (duže od 2 s)
    else:
        await asyncio.sleep(0.2)

    if broj_zahtjeva == 5:
        return 503, None, None  # uvijek Service Unavailable

    tekst = f"Simulirana činjenica za zahtjev {broj_zahtjeva}."
    return 200, tekst, len(tekst)
# ----------------------------------------------------------


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    """Jedan GET-zahtjev. Vraća (status, činjenica, duljina)."""
    if SIMULACIJA:
        return await simulirani_dohvat(broj_zahtjeva)

    async with klijent.get(URL) as odgovor:
        if odgovor.status != 200:
            return odgovor.status, None, None
        podaci = await odgovor.json()
        return 200, podaci["fact"], podaci["length"]


async def dohvati_s_ponavljanjem(klijent, broj_zahtjeva, semafor):
    """Vraća (broj_zahtjeva, broj_pokušaja, činjenica ili None, razlog ili None)."""
    razlog = None

    for pokusaj in range(1, MAKS_POKUSAJA + 1):
        async with semafor:  # svaki pokušaj, i ponovljeni, mora dobiti mjesto
            try:
                status, cinjenica, duljina = await asyncio.wait_for(
                    dohvati_cinjenicu(klijent, broj_zahtjeva), timeout=TIMEOUT
                )
            except asyncio.TimeoutError:
                razlog = f"isteklo vrijeme (više od {TIMEOUT} s)"
            except aiohttp.ClientError as greska:
                return broj_zahtjeva, pokusaj, None, f"greška veze ({greska})"
            else:
                if status == 200:
                    return broj_zahtjeva, pokusaj, cinjenica, None
                if status == 503:
                    razlog = "503 Service Unavailable"
                else:
                    # ostali statusi: odmah neuspjeh, bez ponavljanja
                    return broj_zahtjeva, pokusaj, None, f"HTTP status {status}"
        # ovdje je mjesto na semaforu već oslobođeno

        print(f"Zahtjev {broj_zahtjeva}, pokušaj {pokusaj}: {razlog}")
        if pokusaj < MAKS_POKUSAJA:
            await asyncio.sleep(ODGODE[pokusaj - 1])

    return broj_zahtjeva, MAKS_POKUSAJA, None, razlog


async def main():
    semafor = asyncio.Semaphore(MAKS_AKTIVNIH)

    async with aiohttp.ClientSession() as klijent:
        rezultati = await asyncio.gather(
            *(dohvati_s_ponavljanjem(klijent, i, semafor)
              for i in range(1, BROJ_ZAHTJEVA + 1))
        )

    print()
    uspjesni = 0
    neuspjesni = 0
    ukupno_pokusaja = 0

    for broj, pokusaji, cinjenica, razlog in rezultati:
        ukupno_pokusaja += pokusaji
        if cinjenica is not None:
            uspjesni += 1
            print(f"Zahtjev {broj} (pokušaja: {pokusaji}): {cinjenica}")
        else:
            neuspjesni += 1
            print(f"Zahtjev {broj} (pokušaja: {pokusaji}): NEUSPJEH - {razlog}")

    print(f"\nDohvaćeno činjenica: {uspjesni}")
    print(f"Neuspješnih zahtjeva: {neuspjesni}")
    print(f"Ukupno pokušaja: {ukupno_pokusaja}")


asyncio.run(main())

#Razlika između true i false situacije je samo u tome odakle dolaze odgovori: kad je true: poziva funkciju koja glumi servis i gdje je sve zadano:
# zahtjev kasni u pokušaju 2
#Zahtjev 5 vrati 503 i završi neuspjehom
#ostalo uspije
#_______________________________________________________________________________

#false daje 8 dohvaćenih činjenica, 0 neuspješnih zahtjeva i 8 ukupnih pokušaja