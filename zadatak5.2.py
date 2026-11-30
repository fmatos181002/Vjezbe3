import asyncio
import aiohttp

URL = "https://catfact.ninja/fact"


async def dohvati_cinjenicu(klijent, broj_zahtjeva):
    async with klijent.get(URL) as odgovor:
        if odgovor.status != 200:
            raise Exception(f"Zahtjev {broj_zahtjeva} nije uspio, status: {odgovor.status}")
        podaci = await odgovor.json()

    cinjenica = podaci["fact"]
    duljina = podaci["length"]
    print(f"Primljen odgovor na zahtjev {broj_zahtjeva}")
    return broj_zahtjeva, cinjenica, duljina


async def main():
    async with aiohttp.ClientSession() as klijent:
        rezultati = await asyncio.gather(
            *(dohvati_cinjenicu(klijent, i) for i in range(1, 6))
        )

    # svaki rezultat je (broj_zahtjeva, cinjenica, duljina), duljina je na indeksu 2
    broj, cinjenica, duljina = max(rezultati, key=lambda r: r[2])

    print("\nNajdulja činjenica:")
    print(cinjenica)
    print(f"Duljina: {duljina}")
    print(f"Dohvaćena zahtjevom broj: {broj}")


asyncio.run(main())

#Svih pet zahtjeva pokrenuto je uz asyncio.gather(). Odgovori su stigli redom 2, 4, 1, 3, 5,
# a ne redom kojim su poslani, jer svaki zahtjev traje različito dugo. 
# Nakon prikupljanja rezultata funkcijom max() pronađena je najdulja činjenica: „The heaviest cat on record is Himmy, a Tabby from Queensland, Australia. He weighed nearly 47 pounds (21 kg). He died at the age of 10.”