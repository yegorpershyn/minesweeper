"""
⌚⌚⌚ Project: Minesweeper
Made by Yehor Pershyn

15/04/2026

Tento projekt byl inspirován hrou Minesweeper předinstalovanou ve Windows XP, design políček je plně převzat odtud.
Program se skládá z jediné třídy Minesweeper, která je zodpovědná za všechny herní mechaniky.
Hlavní funkce programu pouze spouští vytvoření instance okna tkinter.
První věc, která se uživateli zobrazí, je herní menu, které uživateli nabízí výběr velikosti mřížky/pole a obtížnosti hry.
Obtížnost hry ovlivňuje množství min umístěných v poli.
Menu bylo implementováno pomocí rozbalovacích seznamů.
Pravidla hry jsou stejná jako v běžném Minesweeperu:
Pole se skládá z políček, která mohou být buď miny, nebo ne.
Pokud je políčko mina, stisknutím na něj hru prohráváte.
Pokud políčko není mina, zobrazí se na něm počet sousedních políček, která jsou minami.
--Pokud má políčko kolem sebe 0 min, zobrazí se také sousední políčka bez min,
stejně jako sousedé těchto sousedních políček bez min, která mají také kolem sebe 0 min.
Tato mechanika hry se nazývá "clearing" (čištění), slouží k úspoře času hráče, protože
je zřejmé, že jakékoli políčko kolem políčka s 0 není mina, takže na něj lze kliknout bez rizika.
Pokud má políčko kolem sebe >= 1 miny, zobrazí se pouze políčko samotné.
Hra končí vítězstvím, když je na každé políčko, které není minou, kliknuto (nebo je zobrazeno funkcí clearing).
Hra má také zabudovaný popisek pro časomíru hry (nápad převzat z jedné z implementací);
popisek pro počet umístěných vlajek a min nasázených v poli, aby uživatel snadno pochopil, kolik min zbývá.
Miny jsou v poli rozmístěny náhodně bez jakýchkoli specifických omezení kromě toho, že na jednom políčku může být pouze jedna mina.
Po umístění min se vypočítá počet okolních min kolem políčka.
Políčko ve hře má 3 stavy: výchozí, kliknuté a označené vlajkou.
Políčko je ve výchozím stavu, pokud na něj ještě nebylo kliknuto/nebylo vyčištěno.
Políčko je ve stavu kliknutém, pokud na něj bylo kliknuto levým tlačítkem/bylo vyčištěno.
Políčko je ve stavu označeném vlajkou po stisknutí pravého tlačítka, pokud na něj byla umístěna vlajka, která brání stisknutí políčka levým tlačítkem (kliknutí a VYČIŠTĚNÍ).
takže pokud je políčko označené vlajkou, nemůže být VYČIŠTĚNO (mohl jsem nechat pole vyčistit i tak, ale přijde mi to trochu neintuitivní).
Políčka jsou objekty tkinter (tlačítka) s obrázkem.
Políčka jsou uložena vnořeném seznamu, který představuje souřadnice pole.
Proměnná self.tiles je však slovník, který v sobě má potřebné vlastnosti i samotné tlačítko.
Po skončení hry se uživateli zobrazí vyskakovací dotazník ano/ne, aby se zjistilo, zda chce pokračovat ve hraní (nápad převzat z jedné z implementací).
Vyskakovací okno ukazuje různé informace pro vítězství a porážku.
pokud ano: hra končí a zobrazí se menu pro výběr režimu hry.
pokud ne: okno se zavře.
Také když se objeví vyskakovací okno, uživateli se ukáže řešení hry (uživatelské rozhraní závisí na tom, zda hráč prohrál nebo vyhrál).
Toto bylo stručné vysvětlení programu.
Všechny důležité detaily a hloubková vysvětlení se nacházejí nad funkcemi a proměnnými dále v kódu.

"""


# ---------------------KNIHOVNY---------------------

from math import ceil
# tkinter
from tkinter import *
# deque pro frontu
from collections import deque
# uniform pro náhodné generování min
from random import randint
# datetime pro časovač
from datetime import datetime
# messagebox pro vyskakovací okno s otázkou na novou hru
from tkinter import messagebox
# ---------------------KONEC KNIHOVEN---------------------

# ---------------------KONSTANTY---------------------
# stavy políčka
# -1 - když není ani kliknuto, ani označeno vlajkou
# 0 - když je kliknuto
# 1 - když je označeno vlajkou
STATE_DEFAULT = -1
STATE_CLICKED = 0
STATE_FLAG = 1

# slovník obtížností hry
# kde klíčem jsou názvy obtížnosti
# hodnota je procento/poměr políček, které by měly být miny
DIFFICULTIES = {
    "easy": 0.1,
    "moderate": 0.15,
    "hard": 0.2
}
# ---------------------KONEC KONSTANT---------------------


class Minesweeper:
    """
    Herní třída Minesweeper, zodpovědná za celou funkčnost hry
    Každá metoda je vysvětlena
    """

    def __init__(self, tk):
        """
        Inicializace všech obrázků použitých v projektu a vytvoření rámce pro okno
        :param tk: objekt tkinter, okno
        """
        # tyto proměnné jsou vysvětleny dále, pouze je zde inicializuji, protože to tak IDE vyžaduje :)
        self.clicked_difficulty = ''
        self.tiles = {}
        self.clicked_counter = 0
        self.start_time = 0
        self.correct_flag_counter = 0
        self.clicked_size = ''
        self.labels = {}
        self.flag_counter = 0

        # proměnná game_over, potřebná k zastavení časovače, když hra skončí
        self.game_over = False

        # výchozí počty min, řádků a sloupců pole, může být změněno uživatelem
        self.mines = 10
        self.size_x = 10
        self.size_y = 10

        # self.images je slovník pro obrázky použité v uživatelském rozhraní pro různá políčka:
        # default - pro nekliknutá a neoznačená políčka
        # clicked - pro prázdná políčka (0 sousedů)
        # mine - pro minu (používá se pouze k zobrazení řešení po skončení hry)
        # flag - pro políčko označené vlajkou
        # not_mine - pro políčka chybně označená vlajkou (používá se pouze k zobrazení řešení po skončení hry)
        # numbers - pro políčka, na která bylo kliknuto a která mají kolem sebe miny (od 1 do 8)
        self.images = {
            "numbers": [],
            "default": PhotoImage(file="default.png"),
            "flag": PhotoImage(file="flag.png"),
            "not_mine": PhotoImage(file="not_mine.png"),
            "found_mine": PhotoImage(file="found_mine.png"),
            "mine": PhotoImage(file="mine.png"),
            "clicked": PhotoImage(file="clicked.png"),
        }
        for tile_number in range(1, 9):
            self.images["numbers"].append(PhotoImage(file = str(tile_number) + ".png"))

        # nastavení rámce
        self.tk = tk
        self.frame = Frame(self.tk)
        self.frame.pack()

        # zobrazení menu
        self.menu()

    def menu(self):
        """
        Zobrazí menu pro výběr velikosti pole
        """

        # štítek pro rozbalovací menu velikosti
        size_menu_label = Label(self.frame, text="Choose the size of the field", font=("Helvetica", 16))
        # možnosti velikostí rozbalovacího menu
        sizes = [
            "10x10",
            "10x20",
            "15x15",
            "15x25",
            "20x20",
        ]
        # datový typ textu velikostí menu
        self.clicked_size = StringVar()
        # výchozí text velikostí menu
        self.clicked_size.set("10x10")
        # Rozbalovací menu pro velikosti
        size_menu = OptionMenu(self.frame, self.clicked_size, *sizes)
        size_menu.config(font=("Helvetica", 16))
        # konfigurace pro možnosti rozbalovacího menu
        self.frame.nametowidget(size_menu.menuname).config(font=("Helvetica", 12))

        # štítek pro rozbalovací menu režimů
        difficulty_menu_label = Label(self.frame, text="Choose the difficulty", font=("Helvetica", 16))
        # Rozbalovací menu pro možnosti obtížnosti
        difficulties = [
            "easy",
            "moderate",
            "hard",
        ]
        # datový typ textu obtížnosti menu
        self.clicked_difficulty = StringVar()
        # výchozí text obtížnosti menu
        self.clicked_difficulty.set("easy")
        # Rozbalovací menu pro obtížnosti
        difficulty_menu = OptionMenu(self.frame, self.clicked_difficulty, *difficulties)
        # šířka, aby se velikost pole neměnila v závislosti na volbě
        difficulty_menu.config(font=("Helvetica", 16), width=8)
        # konfigurace pro možnosti rozbalovacího menu
        self.frame.nametowidget(difficulty_menu.menuname).config(font=("Helvetica", 12))

        # Tlačítko Start
        start_button = Button(self.frame, text="Start", command=self.start)
        start_button.config(font=("Helvetica", 16), bg="green", fg="white")

        # přidání prvků do mřížky s vhodným odsazením shora a zdola
        size_menu_label.grid(pady=(5, 0))
        size_menu.grid(pady=(0, 5))
        difficulty_menu_label.grid(pady=(0,5))
        difficulty_menu.grid(pady=(0,5))
        start_button.grid(pady=(0,5))

    def start(self):
        """
        Spustí hru; vytvoří pole o velikosti zvolené hráčem; přidá políčka do pole; náhodně určí množství a pozici min;
        umístí políčka tak, aby byla logicky uspořádána; přidá časovač hry; přidá štítky pro počítadla vlajek a min.
        """

        self.game_over = False

        # získání vybrané možnosti z rozbalovacího menu
        size = self.clicked_size.get().split("x")
        # změna výchozí velikosti mřížky na zvolenou
        self.size_x, self.size_y = int(size[0]), int(size[1])
        
        difficulty = self.clicked_difficulty.get()
        
        self.mines = ceil(DIFFICULTIES[difficulty] * self.size_x * self.size_y)
        # odstranění nepotřebných prvků UI: tlačítka start, menu možností a štítku
        for widget in self.frame.winfo_children():
            widget.destroy()

        # nastavení nových štítků/UI, které by měly být dynamické, proto je uložíme jako komponentu třídy
        self.labels = {
            "time": Label(self.frame, text="0:00:00"),
            "mines": Label(self.frame, text="Mines: 0"),
            "flags": Label(self.frame, text="Flags: 0")
        }

        # Štítek pro časovač hry
        self.labels["time"].grid(row=0, column=0, columnspan=self.size_y)  # nahoře plná šířka

        # Štítek pro množství min ve hře
        self.labels["mines"].grid(row=self.size_x + 1, column=0, columnspan=int(self.size_y / 2))  # vlevo dole

        # Štítek pro množství použitých vlajek
        self.labels["flags"].grid(row=self.size_x + 1, column=int(self.size_y / 2) - 1, columnspan=int(self.size_y / 2))  # vpravo dole

        # počítadla pro uživatelem vybrané vlajky, pro ty správně umístěné a pro množství kliknutých políček
        self.flag_counter = 0
        self.correct_flag_counter = 0
        self.clicked_counter = 0
        self.start_time = None

        # inicializace časovače
        self.update_timer()

        # políčka jsou uložena jako vnořený seznam, řádky a sloupce jsou reprezentovány jako vnější a vnitřní indexy
        self.tiles = []

        # vytvoření políček
        for x in range(self.size_x):
            self.tiles.append([])
            for y in range(self.size_y):

                # id políčka, potřebné pro usnadnění
                id = str(x) + "_" + str(y)

                # tile_image je ve výchozím stavu pouze výchozí políčko (hráči nejsou poskytnuty žádné informace o políčku)
                tile_image = self.images["default"]

                # samotné políčko je slovník s těmito vlastnostmi
                # is_mine: boolean, True - pokud je políčko mina, False - pokud políčko není mina
                # state: celé číslo, určuje vizuální stav políčka pro UI, ve výchozím stavu - výchozí políčko
                # coordinates: slovník souřadnic, kde klíč x určuje řádek pole, y - sloupec
                # button: objekt Button z tkinteru pro políčko
                # mines: celé číslo, pokud políčko není mina, musíme na něm zobrazit počet min kolem něj
                tile = {
                    "id": id,
                    "is_mine": False,
                    "state": STATE_DEFAULT,
                    "coordinates": {
                        "x": x,
                        "y": y
                    },
                    "button": Button(self.frame, image = tile_image),
                    "mines": 0 # vypočítáno po vytvoření mřížky
                }

                # navázání pro levé kliknutí na tlačítko políčka
                tile["button"].bind("<Button-1>", self.on_click_event_listener(x, y))

                # navázání pro pravé kliknutí na tlačítko políčka
                tile["button"].bind("<Button-3>", self.on_right_click_event_listener(x, y))
                #pro macos
                tile["button"].bind("<Button-2>", self.on_right_click_event_listener(x, y))
                
                # přidání políčka do mřížky s posunem o 1 řádek kvůli časovači
                tile["button"].grid(row = x + 1, column = y)

                # uložení slovníku políčka do slovníku políček
                self.tiles[x].append(tile)

        # generátor min
        for mine_counter in range(self.mines):
            is_placed = False
            # dokud není mina umístěna, zkoušej ji umístit
            while not is_placed:
                
                # vygenerované náhodné souřadnice v poli
                mine_x = randint(0, self.size_x-1)
                mine_y = randint(0, self.size_y-1)
                
                # test, zda to ještě není mina, pak ji tam umísti
                # pokud už to mina je, neumísťuj ji tam 
                if not self.tiles[mine_x][mine_y]["is_mine"]:
                    self.tiles[mine_x][mine_y]["is_mine"] = True
                    is_placed = True

        # cyklus for k nalezení blízkých min a zjištění jejich počtu na políčkách bez min
        for x in range(0, self.size_x):
            for y in range(0, self.size_y):
                # inicializace počítadla blízkých min
                mines_nearby = 0

                # cyklus pro každého souseda políčka (3-8 z nich)
                for neighbor in self.get_adjacent_tiles(x, y):
                    if neighbor["is_mine"]:
                        mines_nearby += 1

                # uložení počtu sousedních políček
                self.tiles[x][y]["mines"] = mines_nearby

        # obnovení štítků, aby se zobrazil správný počet min
        self.refresh_labels()

    def restart(self):
        """
        restartuje hru po skončení hry (game over)
        """

        # zničení rámce se všemi políčky a štítky v něm
        self.frame.destroy()

        # opětovná inicializace třídy ve stejném okně (znovu načte rámec a další věci)
        self.__init__(self.tk)

    def refresh_labels(self):
        """
        obnovuje štítky během hry
        """

        # aktualizace množství vlajek (mění se během hry)
        self.labels["flags"].config(text = "Flags: " + str(self.flag_counter))

        # aktualizace množství min (potřeba jednou na začátku hry)
        self.labels["mines"].config(text = "Mines: " + str(self.mines))

    def has_won(self, victory):
        """
        Metoda zobrazí řešení hry a zeptá se hráče, zda chce pokračovat ve hře, ve vyskakovacím okně
        :param victory: boolean, True - pokud je hra vyhrána, False - pokud prohrána
        """

        # je potřeba zkontrolovat, že je každá mina označena vlajkou a žádné políčko není označeno chybně
        # tímto způsobem není možné ve hře podvádět označením všech políček na poli

        # zobrazení řešení hry
        for x in range(0, self.size_x):
            for y in range(0, self.size_y):
                # pokud hráč vyhrál, zobrazí se jen skutečný stav hry
                if victory:
                    # pokud políčko nebylo mina, změníme obrázek na správný pro políčka s >= 1 minami kolem
                    if not self.tiles[x][y]["is_mine"] and self.tiles[x][y]["mines"] >= 1:
                        self.tiles[x][y]["button"].config(image=self.images["numbers"][self.tiles[x][y]["mines"] - 1])

                    # pokud políčko nebylo mina, změníme obrázek na správný pro políčka s 0 minami kolem
                    elif not self.tiles[x][y]["is_mine"] and self.tiles[x][y]["mines"] == 0:
                        self.tiles[x][y]["button"].config(image=self.images["clicked"])

                    # miny
                    elif self.tiles[x][y]["is_mine"]:
                        self.tiles[x][y]["button"].config(image=self.images["found_mine"])

                # pokud hráč prohrál, ukaž mu jeho chyby
                else:
                    # pokud byla mina nalezena, zobrazí se jako obyčejná mina
                    if self.tiles[x][y]["is_mine"] and self.tiles[x][y]["state"] == STATE_FLAG:
                        self.tiles[x][y]["button"].config(image=self.images["found_mine"])

                    # pokud mina nebyla nalezena, zobrazí se jako červená mina
                    elif self.tiles[x][y]["is_mine"] and self.tiles[x][y]["state"] != STATE_FLAG:
                        self.tiles[x][y]["button"].config(image=self.images["mine"])

                    # pokud bylo políčko označeno vlajkou, ale nebylo mina, zobrazí se přeškrtnutá mina
                    elif not self.tiles[x][y]["is_mine"] and self.tiles[x][y]["state"] == STATE_FLAG:
                        self.tiles[x][y]["button"].config(image=self.images["not_mine"])

                    # pokud jde o políčko s 0 minami kolem, které není mina, zobrazí se jako kliknuté políčko
                    elif not self.tiles[x][y]["is_mine"] and self.tiles[x][y]["mines"] == 0 and self.tiles[x][y]["state"] != STATE_FLAG:
                        self.tiles[x][y]["button"].config(image=self.images["clicked"])

                    # pokud jde o políčko s >= 1 minami kolem, které není mina, zobrazí se jako políčko s číslem
                    elif not self.tiles[x][y]["is_mine"] and self.tiles[x][y]["mines"] >= 1:
                        self.tiles[x][y]["button"].config(image=self.images["numbers"][self.tiles[x][y]["mines"] - 1])

        # aktualizace okna
        self.tk.update()

        # game_over je True, což zastaví časovač
        self.game_over = True

        # zprávy pro vítězství a porážku
        if victory:
            message = f"Your Time Was {self.labels['time'].cget('text')}!" + "\nYou Winned! Wanna Play Again?"
        else:
            message = "You Lost! Play Again?"

        # zeptat se hráče ve vyskakovacím okně, zda chce hrát znovu
        response = messagebox.askyesno("Game Over", message)

        if response:
            # restart, pokud chce hrát
            self.restart()
        else:
            # ukončení, pokud ne
            self.tk.quit()

    def update_timer(self):
        """
        Metoda pro sledování času hry
        """

        # čas je 0, dokud nebyla provedena žádná akce ve hře
        timer = "0:00:00"

        # inicializace času, pokud ještě nebyl inicializován
        if self.start_time is None:
            self.start_time = datetime.now()
        # zjištění uplynulého času, pokud již byl inicializován
        else:
            # čas uplynulý od začátku hry do aktuálního okamžiku
            delta = datetime.now() - self.start_time

            # zaokrouhlení milisekund
            timer = str(delta).split('.')[0]

        # změna textu ve štítku času
        self.labels["time"].config(text = timer)

        # volání této funkce každých 200 milisekund, abychom aktualizovali čas s adekvátním zpožděním
        if not self.game_over:
            self.frame.after(200, self.update_timer)

    def get_adjacent_tiles(self, x, y):
        """
        Najde sousední políčka prohledáním okolí políčka
        Políčko je považováno za sousední, pokud sousedí horizontálně, vertikálně a diagonálně
        :param x: x-ová souřadnice pole, vnější klíč slovníku tiles
        :param y: y-ová souřadnice pole, vnitřní klíč vnějších klíčů slovníku tiles
        :return: vrací seznam políček, která sousedí se zadaným políčkem
        """
        # neighbors je seznam políček (slovníků)
        neighbors = []
        # všech 8 možných sousedních souřadnic, které může políčko mít (horizontálně, vertikálně, diagonálně sousedící)
        coordinates = [
            (x - 1, y - 1),  # vlevo nahoře
            (x - 1, y),  # nahoře uprostřed
            (x - 1, y + 1),  # vpravo nahoře
            (x, y - 1),  # vlevo
            (x, y + 1),  # vpravo
            (x + 1, y - 1),  # vlevo dole
            (x + 1, y),  # dole uprostřed
            (x + 1, y + 1),  # vpravo dole
        ]

        # přidání všech sousedních políček, která existují v poli
        for coordinate in coordinates:
            if 0 <= coordinate[0] < self.size_x and 0 <= coordinate[1] < self.size_y:
                neighbors.append(self.tiles[coordinate[0]][coordinate[1]])

        return neighbors

    def on_click_event_listener(self, x, y):
        """
        Lambda funkce pro levé kliknutí na tlačítko políčka (může být vyjádřena přímo v tlačítku)
        :param x: x-ová souřadnice pole, vnější klíč slovníku tiles
        :param y: y-ová souřadnice pole, vnitřní klíč vnějších klíčů slovníku tiles
        :return: akce provedená na tlačítku, nic užitečného
        """

        return lambda Button: self.on_click(self.tiles[x][y])

    def on_right_click_event_listener(self, x, y):
        """
        Lambda funkce pro pravé kliknutí na tlačítko políčka (může být vyjádřena přímo v tlačítku)
        :param x: x-ová souřadnice pole, vnější klíč slovníku tiles
        :param y: y-ová souřadnice pole, vnitřní klíč vnějších klíčů slovníku tiles
        :return: akce provedená na tlačítku, nic užitečného
        """

        return lambda Button: self.on_right_click(self.tiles[x][y])

    def on_click(self, tile):
        """
        Naslouchač události pro levé kliknutí. Pokud je políčko mina, ukončí hru. Pokud to bylo poslední políčko bez miny, ukončí hru.
        Pokud políčko nebylo ani jedno z předchozích, zobrazí na něm číslo,
        a pokud je políčko nula (žádné miny kolem), pokusí se odkrýt co nejvíce políček to jde,
        podle pravidla, že je dovoleno odkrýt políčko POUZE pokud je sousedem jiného prázdného políčka,
        a to prázdné políčko má řetězec sousedů, který vede k původnímu kliknutému políčku.
        :param tile: políčko, na které bylo kliknuto
        :return: nic
        """

        # pokud je políčko mina, hra je ztracena
        if tile["is_mine"]:
            # volání funkce has_won s atributem false
            self.has_won(False)
            # ukončení funkce
            return

        # pokud to není mina, pak je to běžné políčko
        # pokud kolem tohoto políčka nejsou žádné miny, můžeme odkrýt okolí
        # takové políčko na sobě nemá žádné číslo
        if tile["mines"] == 0:

            # změna obrázku na odpovídající
            tile["button"].config(image = self.images["clicked"])

            # volání funkce pro odkrytí okolí
            self.clear_surrounding_tiles(tile["id"])

        # jinak má políčko na sobě číslo, protože má kolem sebe miny
        else:

            # nastavení obrázku pro políčko (self.images["numbers"] je seznam, takže začíná od nuly)
            tile["button"].config(image = self.images["numbers"][tile["mines"]-1])

        # nastavení tohoto políčka jako kliknutého, pokud se tak ještě nestalo
        if tile["state"] != STATE_CLICKED:
            tile["state"] = STATE_CLICKED

            # přidání do počítadla kliknutí
            self.clicked_counter += 1

        # pokud se počet kliknutých políček rovná počtu políček bez min, pak hráč vyhrál
        if self.clicked_counter == (self.size_x * self.size_y) - self.mines:
            self.has_won(True)

    def on_right_click(self, tile):
        """
        Naslouchač události pro pravé kliknutí, označí kliknuté políčko vlajkou a aktualizuje s tím spojené informace.
        Pokud již bylo políčko označeno, vlajku odstraní.
        :param tile: políčko
        :return: nic
        """

        # pokud na políčko ještě nebylo kliknuto, můžeme na něj přidat vlajku
        if tile["state"] == STATE_DEFAULT:
            # změna obrázku na vlajku
            tile["button"].config(image = self.images["flag"])

            # změna stavu políčka na označené vlajkou
            tile["state"] = STATE_FLAG

            # zrušení vazby tlačítka, aby na něj nebylo možné kliknout levým tlačítkem
            tile["button"].unbind("<Button-1>")

            # pokud je políčko mina, zvýšíme correct_flag_counter
            if tile["is_mine"]:
                self.correct_flag_counter += 1

            # zvýšení univerzálního počítadla vlajek a aktualizace štítků
            self.flag_counter += 1

        # pokud je označeno vlajkou, vlajku odstraníme
        elif tile["state"] == STATE_FLAG:

            # změna obrázku a stavu na výchozí
            tile["button"].config(image = self.images["default"])
            tile["state"] = STATE_DEFAULT

            # obnovení vazby tlačítka, aby bylo opět klikatelné levým tlačítkem
            tile["button"].bind("<Button-1>", self.on_click_event_listener(tile["coordinates"]["x"], tile["coordinates"]["y"]))
            # pokud bylo políčko mina, musíme snížit correct_flag_counter
            if tile["is_mine"]:
                self.correct_flag_counter -= 1

            # snížení univerzálního počítadla vlajek a aktualizace štítků
            self.flag_counter -= 1

        # aktualizace štítků
        self.refresh_labels()

    def clear_surrounding_tiles(self, id):
        """
        Fronta je pro tento typ problému docela šikovná, protože
        je fronta navržena tak, aby se do ní prvky vkládaly na konec,
        a odebíraly se ze začátku fronty.
        Potřebujeme odkrýt nejen sousedy původního políčka, ale také sousedy jeho sousedů a tak dále
        tohle je rekurentní problém, takže je potřeba použít vhodné techniky pro jeho vyřešení
        Definujme frontu s počátečním prvkem, kterým je původní 0 políčko.
        Pak začneme cyklus, který skončí, když bude fronta prázdná,
        odebereme prvek ze začátku fronty,
        získáme jeho sousedy a zavoláme funkci clear_tiles pro každého z jeho sousedů
        v této funkci se zkontroluje, zda tento soused již nebyl ovlivněn (zda už se na něj nekliklo),
        takové políčko by se nemělo odkrývat, protože se už nějakým způsobem ukázalo.
        Pokud na tohoto souseda NEBYLO kliknuto (STATE_DEFAULT), musíme toto políčko ukázat,
        pokud políčko nemá kolem sebe také žádné miny, ukážeme ho jako prázdné políčko A přidáme toto sousední políčko do fronty,
        jinak prostě jen na políčku ukážeme počet min kolem něj.
        tímto způsobem nejprve odkryjeme všechna sousední políčka původního políčka, pak všechny sousedy sousedních políček,
        a tak dále, dokud nebudou žádná sousední políčka, která mají kolem sebe 0 min.

        :param id: řetězec, id políčka x_y souřadnice
        """
        # inicializace fronty
        queue = deque([id])

        # cyklus pro frontu
        while len(queue) != 0:
            # rozdělení id na souřadnice x a y pro metodu get_adjacent_tiles
            key = queue.popleft()
            parts = key.split("_")
            x = int(parts[0])
            y = int(parts[1])
            # průchod všemi sousedy políčka
            for tile in self.get_adjacent_tiles(x, y):
                self.clear_tile(tile, queue)

    def clear_tile(self, tile, queue):
        """
        odkryje políčko a v případě potřeby ho přidá do fronty, detailněji popsáno v clear_surrounding_tiles
        :param tile: slovník, informace o políčku
        :param queue: deque (fronta), která může být ovlivněna touto funkcí z clear_surrounding_tiles
        """

        # pokud již bylo políčko nějakým způsobem zobrazeno, nepotřebujeme ho znovu zobrazovat (už nějak vypadá),
        # a cokoli kolem něj (nepomáhá hráči)
        if tile["state"] != STATE_DEFAULT:
            return

        # pokud kolem nejsou žádné miny, změníme obrázek políčka na prázdné kliknuté a přidáme toto políčko do fronty,
        # abychom zkontrolovali i sousedy tohoto políčka
        if tile["mines"] == 0 and not tile["is_mine"]:
            tile["button"].config(image = self.images["clicked"])
            queue.append(tile["id"])
            # na políčko bylo kliknuto automaticky
            tile["state"] = STATE_CLICKED
            self.clicked_counter += 1

        # pokud jsou poblíž nějaké miny, jen zobrazte jejich počet na políčku
        elif tile["mines"] > 0 and not tile["is_mine"]:
            tile["button"].config(image = self.images["numbers"][tile["mines"]-1])
            # na políčko bylo kliknuto automaticky
            tile["state"] = STATE_CLICKED
            self.clicked_counter += 1


def main():
    """
    hlavní funkce programu, vytvoří a nakonfiguruje okno a udržuje smyčku okna,
    vytvoří instanci herní třídy Minesweeper
    """
    # vytvoření objektu tkinter
    window = Tk()

    # název programu
    window.title("Minesweeper by Yehor")

    # vytvoření instance třídy MineSweeper
    minesweeper = Minesweeper(window)

    # spuštění smyčky okna
    window.mainloop()


if __name__ == "__main__":
    main()

