import heapq
from typing import Any, Optional

class Cvor:
    def __init__(self, stanje: Any, roditelj: Optional['Cvor'] = None, akcija: Optional[str] = None, 
                 cijena: float = 0, heuristika: float = 0):
        self.stanje = stanje
        self.roditelj = roditelj
        self.akcija = akcija
        self.cijena = cijena
        self.heuristika = heuristika
        self.ukupna_cijena = cijena + heuristika
    
    def __lt__(self, other):
        return self.ukupna_cijena < other.ukupna_cijena

class AStarPlaner:
    def __init__(self):
        self.stanja = set()
        self.akcije = {}
        self.funkcija_cijene = {}
        self.heuristicke_vrijednosti = {}
        self.pocetno_stanje = None
        self.ciljno_stanje = None
    
    def unos_problema(self):
        print("=== UNOS PODATAKA O PROBLEMU PLANIRANJA ===\n")
        
        # Unos stanja
        unos_stanja = input("Unesite sva stanja (odvojena zarezom): ")
        self.stanja = set(s.strip() for s in unos_stanja.split(','))
        print(f"Unesena stanja: {self.stanja}\n")
        
        # Unos početnog stanja
        self.pocetno_stanje = input("Unesite početno stanje: ").strip()
        while self.pocetno_stanje not in self.stanja:
            print(f"Pogrešno stanje! Dostupna stanja: {self.stanja}")
            self.pocetno_stanje = input("Unesite početno stanje: ").strip()
        
        # Unos ciljnog stanja
        self.ciljno_stanje = input("Unesite ciljno stanje: ").strip()
        while self.ciljno_stanje not in self.stanja:
            print(f"Pogrešno stanje! Dostupna stanja: {self.stanja}")
            self.ciljno_stanje = input("Unesite ciljno stanje: ").strip()
        
        # Unos akcija
        print("\nUnesite akcije i njihove učinke:")
        self.akcije = {}
        while True:
            akcija = input("Unesite naziv akcije (ili 'kraj' za završetak): ").strip()
            if akcija.lower() == 'kraj':
                break
            
            unos_učinaka = input(f"Unesite učinke akcije '{akcija}' (format: stanje1->stanje2, stanje3->stanje4): ").strip()
            učinci = {}
            
            for učinak in unos_učinaka.split(','):
                if '->' in učinak:
                    izvor, odredište = učinak.split('->')
                    izvor = izvor.strip()
                    odredište = odredište.strip()
                    if izvor in self.stanja and odredište in self.stanja:
                        učinci[izvor] = odredište
                    else:
                        print(f"Upozorenje: Stanje {izvor} ili {odredište} nije u skupu stanja!")
            
            self.akcije[akcija] = učinci
            print(f"Akcija '{akcija}' dodana s učincima: {učinci}")
        
        # Definicija funkcije cijene
        print("\nDefiniranje funkcije cijene:")
        self.funkcija_cijene = {}
        for akcija in self.akcije:
            while True:
                try:
                    cijena = float(input(f"Unesite cijenu za akciju '{akcija}': "))
                    self.funkcija_cijene[akcija] = cijena
                    break
                except ValueError:
                    print("Unesite valjani broj!")
        
        # Definicija heurističke funkcije
        print("\nDefiniranje heurističke funkcije:")
        self.heuristicke_vrijednosti = {}
        for stanje in self.stanja:
            while True:
                try:
                    heuristika = float(input(f"Unesite heurističku vrijednost za stanje '{stanje}': "))
                    self.heuristicke_vrijednosti[stanje] = heuristika
                    break
                except ValueError:
                    print("Unesite valjani broj!")
    
    def heuristicka_funkcija(self, stanje):
        return self.heuristicke_vrijednosti.get(stanje, float('inf'))
    
    def funkcija_prijelaza(self, stanje, akcija):
        if stanje in self.akcije.get(akcija, {}):
            return self.akcije[akcija][stanje]
        return None
    
    def izgradi_graf_pretrazivanja(self):
        graf = {}
        for stanje in self.stanja:
            graf[stanje] = []
            for akcija in self.akcije:
                sljedece_stanje = self.funkcija_prijelaza(stanje, akcija)
                if sljedece_stanje is not None:
                    cijena = self.funkcija_cijene.get(akcija, 1.0)
                    graf[stanje].append((akcija, sljedece_stanje, cijena))
        return graf
    
    def a_star_pretrazivanje(self):
        graf = self.izgradi_graf_pretrazivanja()
        
        pocetni_cvor = Cvor(self.pocetno_stanje, None, None, 0, self.heuristicka_funkcija(self.pocetno_stanje))
        otvoreni_skup = [pocetni_cvor]
        zatvoreni_skup = set()
        posjecene_cijene = {self.pocetno_stanje: 0}
        
        print("\n=== PROCES A* PRETRAŽIVANJA ===")
        
        while otvoreni_skup:
            trenutni_cvor = heapq.heappop(otvoreni_skup)
            
            if trenutni_cvor.stanje == self.ciljno_stanje:
                print("Pronađeno ciljno stanje!")
                return self._rekonstruiraj_put(trenutni_cvor)
            
            zatvoreni_skup.add(trenutni_cvor.stanje)
            
            for akcija, sljedece_stanje, cijena in graf.get(trenutni_cvor.stanje, []):
                if sljedece_stanje in zatvoreni_skup:
                    continue
                
                nova_cijena = trenutni_cvor.cijena + cijena
                if sljedece_stanje not in posjecene_cijene or nova_cijena < posjecene_cijene[sljedece_stanje]:
                    posjecene_cijene[sljedece_stanje] = nova_cijena
                    heuristika = self.heuristicka_funkcija(sljedece_stanje)
                    novi_cvor = Cvor(sljedece_stanje, trenutni_cvor, akcija, nova_cijena, heuristika)
                    heapq.heappush(otvoreni_skup, novi_cvor)
        
        print("Nije pronađen put do ciljnog stanja!")
        return [], [], float('inf')
    
    def _rekonstruiraj_put(self, cvor):
        akcije = []
        stanja = []
        trenutni = cvor
        
        while trenutni.roditelj is not None:
            akcije.append(trenutni.akcija)
            stanja.append(trenutni.stanje)
            trenutni = trenutni.roditelj
        
        stanja.append(self.pocetno_stanje)
        akcije.reverse()
        stanja.reverse()
        
        return akcije, stanja, cvor.cijena
    
    def rijesi(self):
        self.unos_problema()
        
        print("\n=== IZVOĐENJE A* ALGORITMA ===")
        akcije, stanja, ukupna_cijena = self.a_star_pretrazivanje()
        
        print("\n=== REZULTATI ===")
        if akcije:
            print(f"Pronađen optimalan put s ukupnom cijenom: {ukupna_cijena}")
            print("\nPlan akcija:")
            for i, akcija in enumerate(akcije):
                print(f"  {i+1}. {akcija} (iz {stanja[i]} u {stanja[i+1]})")
            
            print(f"\nPut kroz stanja: {' -> '.join(stanja)}")
        else:
            print("Nije pronađen put od početnog do ciljnog stanja!")
        

if __name__ == "__main__":
    planer = AStarPlaner()
    planer.rijesi()