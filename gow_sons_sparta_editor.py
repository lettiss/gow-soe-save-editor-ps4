
import copy
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path


APP_TITLE = "God of War: Sons of Sparta - Wallet Editor"
MAX_QUANTITY = 2147483647
DEFAULT_QUANTITY = 999999

FLAGS_TO_REMOVE = (
    "loot_epic_temple",
)

# Lista fechada: somente estes 40 itens podem ser alterados.
# Não adicionar regras genéricas por prefixo ou categoria.

CATALOG = {
    # Ingredientes
    "loot_common_charm": "Resquícios de Podridão",
    "loot_common_wing": "Asa da Divagação",
    "loot_common_fang": "Presa do Medo",
    "loot_rare_tail": "Ponta da Cauda",
    "loot_rare_feather": "Pena de Ave",
    "loot_common_shell": "Concha do Mar",
    "loot_rare_fur": "Monte de Pelo",
    "loot_epic_charm_physical": "Semente de Romã",
    "loot_epic_charm_magical": "Coração do Pavor",
    "loot_mythic_boar_jr": "Presa de Ouro",
    "loot_mythic_lost_boy": "Pelo de Leão",
    "loot_epic_gorgon": "Lágrima de Pedra",
    "loot_mythic_ladon": "Escama de Serpente",
    "loot_mythic_circe": "Garra de Gato",
    "loot_boss_cyclops": "Olho de Ciclope",
    "loot_epic_siren": "Cabelo Loiro",
    "loot_rare_charm": "Poeira da Morte",

    # Oferendas
    "loot_epic_nike": "Oliva de Nike",
    "loot_epic_hestia": "Oliva de Héstia",
    "loot_epic_demeter": "Oliva de Deméter",
    "loot_epic_dionysus": "Oliva de Dionísio",
    "loot_epic_artemis": "Oliva de Ártemis",
    "loot_epic_apollo": "Oliva de Apolo",
    "loot_mythic_nike": "Coroa Dourada",
    "loot_mythic_hestia": "Fardo Eterno",
    "loot_mythic_demeter": "Cornucópia Radiante",
    "loot_mythic_dionysus": "Pinha Divina",
    "loot_mythic_artemis": "Amaranto Imortal",
    "loot_mythic_apollo": "Jacinto Imortal",

    # Moeda
    "loot_orb_red": "Orbe de Sangue",
    "loot_currency": "Barra de Ferro",

    # Materiais
    "loot_common_spear": "Sucata Enferrujada",
    "loot_common_shield": "Minério Bruto",
    "loot_rare_spear": "Metal Reluzente",
    "loot_rare_shield": "Placa Durável",
    "loot_epic_spear_tip": "Pedra de Amolar de Creta",
    "loot_epic_spear_tip_status": "Cristal Egeu",
    "loot_epic_spear_grip": "Couro Coríntio",
    "loot_epic_spear_tail": "Sal Jônico",
    "loot_epic_shield": "Liga Metálica do Elísio",
}


# Ordem e organização visual das categorias.
CATEGORIES = {
    "Ingredientes": [
        "loot_common_charm",
        "loot_common_wing",
        "loot_common_fang",
        "loot_rare_tail",
        "loot_rare_feather",
        "loot_common_shell",
        "loot_rare_fur",
        "loot_epic_charm_physical",
        "loot_epic_charm_magical",
        "loot_mythic_boar_jr",
        "loot_mythic_lost_boy",
        "loot_epic_gorgon",
        "loot_mythic_ladon",
        "loot_mythic_circe",
        "loot_boss_cyclops",
        "loot_epic_siren",
        "loot_rare_charm",
    ],

    "Oferendas": [
        "loot_epic_nike",
        "loot_epic_hestia",
        "loot_epic_demeter",
        "loot_epic_dionysus",
        "loot_epic_artemis",
        "loot_epic_apollo",
        "loot_mythic_nike",
        "loot_mythic_hestia",
        "loot_mythic_demeter",
        "loot_mythic_dionysus",
        "loot_mythic_artemis",
        "loot_mythic_apollo",
    ],

    "Moeda": [
        "loot_orb_red",
        "loot_currency",
    ],

    "Materiais": [
        "loot_common_spear",
        "loot_common_shield",
        "loot_rare_spear",
        "loot_rare_shield",
        "loot_epic_spear_tip",
        "loot_epic_spear_tip_status",
        "loot_epic_spear_grip",
        "loot_epic_spear_tail",
        "loot_epic_shield",
    ],
}


def decode_save(data):
    if len(data) < 16:
        raise ValueError("Arquivo muito pequeno.")

    header = data[:12]
    payload = data[12:]

    if len(payload) % 4 != 0:
        raise ValueError(
            "O tamanho do conteúdo não é compatível com UTF-32LE."
        )

    chars = []

    for i in range(0, len(payload), 4):
        cp = int.from_bytes(payload[i:i + 4], "little")

        if cp:
            chars.append(chr(cp))

    decoded = "".join(chars)
    reconstructed = '{"v' + decoded

    parsed = None
    suffix = ""

    # Mantém a compatibilidade com o formato observado nos saves.
    for cut in range(4):
        candidate = reconstructed[:-cut] if cut else reconstructed

        try:
            parsed = json.loads(candidate)
            suffix = reconstructed[len(candidate):]
            break
        except json.JSONDecodeError:
            continue

    if parsed is None:
        raise ValueError(
            "Não foi possível interpretar o JSON. "
            "Verifique se o save está descriptografado."
        )

    root_key = "gameSaveDataV2ref"

    if root_key not in parsed:
        raise ValueError(
            "A estrutura gameSaveDataV2ref não foi encontrada."
        )

    return header, suffix, parsed, root_key


def encode_save(header, suffix, parsed):
    raw = json.dumps(
        parsed,
        ensure_ascii=False,
        separators=(",", ":")
    )

    if not raw.startswith('{"v'):
        raise ValueError("Formato JSON inesperado.")

    payload_text = raw[3:] + suffix
    payload = bytearray()

    for char in payload_text:
        payload.extend(ord(char).to_bytes(4, "little"))

    return header + bytes(payload)


def read_inner(root, key):
    raw = root.get(key, "{}")

    if isinstance(raw, dict):
        return copy.deepcopy(raw)

    try:
        result = json.loads(raw or "{}")
        return result if isinstance(result, dict) else {}
    except (TypeError, json.JSONDecodeError):
        return {}


def write_inner(root, key, obj):
    root[key] = json.dumps(
        obj,
        ensure_ascii=False,
        separators=(",", ":")
    )


def ensure_found_item(root, item_id):
    progression = read_inner(root, "progressionFlagsJson")

    micro = progression.get("microFlags", {})

    if not isinstance(micro, dict):
        micro = {}

    keys = micro.get("keyData", [])
    values = micro.get("valueData", [])

    if not isinstance(keys, list):
        keys = []

    if not isinstance(values, list):
        values = []

    if "FoundItems" in keys:
        index = keys.index("FoundItems")
    else:
        index = len(keys)
        keys.append("FoundItems")

    while len(values) <= index:
        values.append({"data": []})

    entry = values[index]

    if not isinstance(entry, dict):
        entry = {"data": []}
        values[index] = entry

    if not isinstance(entry.get("data"), list):
        entry["data"] = []

    if item_id not in entry["data"]:
        entry["data"].append(item_id)

    micro["keyData"] = keys
    micro["valueData"] = values
    progression["microFlags"] = micro

    write_inner(root, "progressionFlagsJson", progression)


def remove_found_item(root, item_id):
    progression = read_inner(root, "progressionFlagsJson")

    micro = progression.get("microFlags", {})

    if not isinstance(micro, dict):
        return

    keys = micro.get("keyData", [])
    values = micro.get("valueData", [])

    if not isinstance(keys, list):
        return

    if not isinstance(values, list):
        return

    if "FoundItems" not in keys:
        return

    index = keys.index("FoundItems")

    if index >= len(values):
        return

    entry = values[index]

    if not isinstance(entry, dict):
        return

    data = entry.get("data", [])

    if not isinstance(data, list):
        return

    # Remove todas as ocorrências do ID, caso existam duplicatas.
    filtered = [
        value for value in data
        if value != item_id
    ]

    if len(filtered) == len(data):
        return

    entry["data"] = filtered

    micro["keyData"] = keys
    micro["valueData"] = values
    progression["microFlags"] = micro

    write_inner(root, "progressionFlagsJson", progression)


class SaveEditor:
    def __init__(self, window):
        self.window = window
        self.window.title(APP_TITLE)
        self.window.geometry("940x720")
        self.window.minsize(760, 540)

        self.save_path = None
        self.header = None
        self.suffix = ""
        self.parsed = None
        self.root_key = "gameSaveDataV2ref"

        # Mantém a ordem original do catálogo.
        self.catalog = dict(CATALOG)

        self.quantities = {}
        self.original_quantities = {}
        self.wallet_original = []

        self.build_interface()

    def build_interface(self):
        top = ttk.Frame(self.window, padding=10)
        top.pack(fill="x")

        ttk.Button(
            top,
            text="Abrir save .dat",
            command=self.open_save
        ).pack(side="left", padx=4)

        ttk.Button(
            top,
            text="Exportar save editado",
            command=self.export_save
        ).pack(side="left", padx=4)

        ttk.Button(
            top,
            text="Recarregar original",
            command=self.reload_save
        ).pack(side="left", padx=4)

        ttk.Separator(self.window).pack(fill="x", pady=5)

        info = ttk.Frame(self.window, padding=(12, 4))
        info.pack(fill="x")

        self.status = tk.StringVar(
            value="Abra um save descriptografado para começar."
        )

        ttk.Label(
            info,
            textvariable=self.status,
            wraplength=890
        ).pack(anchor="w")

        bulk = ttk.LabelFrame(
            self.window,
            text="Alteração em massa",
            padding=10
        )
        bulk.pack(fill="x", padx=12, pady=8)

        ttk.Label(
            bulk,
            text="Quantidade para aplicar aos itens zerados:"
        ).pack(side="left", padx=5)

        self.bulk_value = tk.StringVar(value="999999")

        ttk.Entry(
            bulk,
            textvariable=self.bulk_value,
            width=12
        ).pack(side="left", padx=5)

        ttk.Button(
            bulk,
            text="Aplicar aos itens zerados",
            command=self.apply_to_zero_items
        ).pack(side="left", padx=5)

        ttk.Button(
            bulk,
            text="Definir todos como 999999",
            command=self.set_all_999999
        ).pack(side="left", padx=5)

        ttk.Label(
            bulk,
            text="40 itens autorizados."
        ).pack(side="left", padx=10)

        table_frame = ttk.Frame(self.window, padding=10)
        table_frame.pack(fill="both", expand=True)

        columns = ("item_id", "quantity")

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="tree headings",
            selectmode="browse"
        )

        self.table.heading("#0", text="Categoria / Item")
        self.table.heading("item_id", text="ID interno")
        self.table.heading("quantity", text="Quantidade")

        self.table.column(
            "#0",
            width=280,
            minwidth=200,
            stretch=True
        )

        self.table.column(
            "item_id",
            width=370,
            minwidth=220
        )

        self.table.column(
            "quantity",
            width=120,
            minwidth=90,
            anchor="center"
        )

        self.table.tag_configure(
            "category",
            font=("Segoe UI", 10, "bold")
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.table.bind("<Double-1>", self.edit_quantity)

        bottom = ttk.Frame(self.window, padding=10)
        bottom.pack(fill="x")

        ttk.Label(
            bottom,
            text=(
                "Dica: expanda uma categoria e dê dois cliques "
                "na coluna Quantidade para editar um item."
            )
        ).pack(anchor="w")

    def open_save(self):
        filename = filedialog.askopenfilename(
            title="Selecione o save descriptografado",
            filetypes=[
                ("Save DAT", "*.dat"),
                ("Todos os arquivos", "*.*")
            ]
        )

        if not filename:
            return

        try:
            path = Path(filename)
            data = path.read_bytes()

            (
                header,
                suffix,
                parsed,
                root_key
            ) = decode_save(data)

            self.save_path = path
            self.header = header
            self.suffix = suffix
            self.parsed = parsed
            self.root_key = root_key

            self.load_wallet()

            self.status.set(
                f"Save carregado: {self.save_path.name} | "
                f"{len(self.catalog)} itens disponíveis."
            )

        except Exception as exc:
            messagebox.showerror("Erro", str(exc))
            self.status.set("Falha ao abrir o save.")

    def load_wallet(self):
        root = self.parsed[self.root_key]
        wallet = read_inner(root, "walletJson")

        self.wallet_original = wallet.get("walletItems", [])

        if not isinstance(self.wallet_original, list):
            self.wallet_original = []

        self.quantities = {}
        self.original_quantities = {}

        for item_id in self.catalog:
            self.quantities[item_id] = 0
            self.original_quantities[item_id] = 0

        # Soma eventuais registros repetidos do mesmo item.
        for item in self.wallet_original:
            if not isinstance(item, dict):
                continue

            item_id = item.get("itemId")

            if item_id not in self.catalog:
                continue

            try:
                quantity = int(item.get("quantity", 0))
            except (ValueError, TypeError):
                quantity = 0

            self.quantities[item_id] += quantity
            self.original_quantities[item_id] += quantity

        self.refresh_table()

    def refresh_table(self):
        for row in self.table.get_children():
            self.table.delete(row)

        for category, item_ids in CATEGORIES.items():
            category_iid = f"category_{category.lower()}"

            self.table.insert(
                "",
                "end",
                iid=category_iid,
                text=category,
                tags=("category",),
                open=True
            )

            for item_id in item_ids:
                label = self.catalog[item_id]
                quantity = self.quantities.get(item_id, 0)

                self.table.insert(
                    category_iid,
                    "end",
                    iid=item_id,
                    text=label,
                    values=(item_id, quantity)
                )

    def edit_quantity(self, event):
        region = self.table.identify("region", event.x, event.y)

        if region != "cell":
            return

        column = self.table.identify_column(event.x)
        row = self.table.identify_row(event.y)

        # A coluna #2 corresponde à Quantidade.
        if column != "#2" or not row:
            return

        # Impede a edição dos títulos das categorias.
        if row not in self.catalog:
            return

        bbox = self.table.bbox(row, column)

        if not bbox:
            return

        x, y, width, height = bbox
        current = self.quantities.get(row, 0)

        editor = ttk.Entry(self.table)
        editor.place(x=x, y=y, width=width, height=height)
        editor.insert(0, str(current))
        editor.select_range(0, "end")
        editor.focus()

        finished = {"value": False}

        def save_value(_event=None):
            if finished["value"]:
                return

            finished["value"] = True

            try:
                value = int(editor.get())

                if value < 0 or value > MAX_QUANTITY:
                    raise ValueError()

                self.quantities[row] = value

                self.table.set(
                    row,
                    "quantity",
                    str(value)
                )

                self.status.set(
                    f"{self.catalog[row]}: quantidade definida para {value}. "
                    "A flag FoundItems será sincronizada na exportação."
                )

            except ValueError:
                messagebox.showwarning(
                    "Quantidade inválida",
                    f"Digite um número inteiro entre 0 e {MAX_QUANTITY}."
                )

            finally:
                if editor.winfo_exists():
                    editor.destroy()

        editor.bind("<Return>", save_value)
        editor.bind("<FocusOut>", save_value)
        editor.bind("<Escape>", lambda _e: editor.destroy())

    def apply_to_zero_items(self):
        try:
            value = int(self.bulk_value.get())

            if value < 0 or value > MAX_QUANTITY:
                raise ValueError()

        except ValueError:
            messagebox.showwarning(
                "Valor inválido",
                f"Digite um inteiro entre 0 e {MAX_QUANTITY}."
            )
            return

        changed = 0

        for item_id in self.catalog:
            if self.quantities.get(item_id, 0) == 0:
                self.quantities[item_id] = value
                changed += 1

        self.refresh_table()

        self.status.set(
            f"{changed} itens zerados receberam a quantidade {value}. "
            "As flags FoundItems serão sincronizadas na exportação."
        )

    def set_all_999999(self):
        for item_id in self.catalog:
            self.quantities[item_id] = DEFAULT_QUANTITY

        self.refresh_table()

        self.status.set(
            f"Todos os {len(self.catalog)} itens foram definidos "
            f"para {DEFAULT_QUANTITY}. "
            "As flags FoundItems serão sincronizadas na exportação."
        )

    def reload_save(self):
        if not self.save_path:
            return

        if not messagebox.askyesno(
            "Descartar alterações",
            "Deseja descartar todas as alterações e recarregar "
            "o save original?"
        ):
            return

        try:
            data = self.save_path.read_bytes()

            (
                self.header,
                self.suffix,
                self.parsed,
                self.root_key
            ) = decode_save(data)

            self.load_wallet()
            self.status.set("Save original recarregado.")

        except Exception as exc:
            messagebox.showerror("Erro", str(exc))

    def export_save(self):
        if not self.parsed or not self.save_path:
            messagebox.showwarning(
                "Nenhum save",
                "Abra um save antes de exportar."
            )
            return

        if not messagebox.askyesno(
            "Confirmar exportação",
            "Será criado um novo arquivo .dat. "
            "O save original não será sobrescrito. Continuar?"
        ):
            return

        destination = filedialog.asksaveasfilename(
            title="Salvar novo save editado",
            initialfile=self.save_path.stem + "_edited.dat",
            defaultextension=".dat",
            filetypes=[("Save DAT", "*.dat")]
        )

        if not destination:
            return

        try:
            # Trabalha em uma cópia para não alterar o save carregado.
            output_data = copy.deepcopy(self.parsed)
            root = output_data[self.root_key]

            wallet = read_inner(root, "walletJson")
            items = wallet.get("walletItems", [])

            if not isinstance(items, list):
                items = []

            # Mantém todos os itens que não pertencem à lista autorizada.
            # Para os itens autorizados, mantém somente um registro por ID.
            new_items = []
            existing = {}

            for item in items:
                if not isinstance(item, dict):
                    new_items.append(item)
                    continue

                item_id = item.get("itemId")

                if item_id not in self.catalog:
                    new_items.append(item)
                    continue

                if item_id not in existing:
                    existing[item_id] = item
                    new_items.append(item)

            found_updates = []
            found_removals = []

            for item_id in self.catalog:
                quantity = self.quantities.get(item_id, 0)
                old_quantity = self.original_quantities.get(item_id, 0)

                if item_id in existing:
                    existing[item_id]["quantity"] = quantity

                elif quantity > 0:
                    new_item = {
                        "itemId": item_id,
                        "quantity": quantity
                    }
                    new_items.append(new_item)
                    existing[item_id] = new_item

                # Transição de zero para positivo: adiciona a flag.
                if old_quantity == 0 and quantity > 0:
                    found_updates.append(item_id)

                # Transição de positivo para zero: remove a flag.
                elif old_quantity > 0 and quantity == 0:
                    found_removals.append(item_id)

            wallet["walletItems"] = new_items
            write_inner(root, "walletJson", wallet)

            # Sincroniza FoundItems conforme as alterações realizadas.
            for item_id in found_updates:
                ensure_found_item(root, item_id)

            for item_id in found_removals:
                remove_found_item(root, item_id)

            # Limpa flags obsoletas sem alterar quantidades no Wallet.
            for item_id in FLAGS_TO_REMOVE:
                remove_found_item(root, item_id)

            output = encode_save(
                self.header,
                self.suffix,
                output_data
            )

            Path(destination).write_bytes(output)

            messagebox.showinfo(
                "Exportação concluída",
                "Novo save criado com sucesso.\n\n"
                f"{destination}\n\n"
                "O arquivo original foi preservado."
            )

            self.status.set(
                "Exportação concluída. Teste o novo arquivo no jogo."
            )

        except Exception as exc:
            messagebox.showerror(
                "Erro na exportação",
                str(exc)
            )


if __name__ == "__main__":
    window = tk.Tk()
    app = SaveEditor(window)
    window.mainloop()
