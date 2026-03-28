import sys
from pathlib import Path
from typing import List

from PIL import Image

# =========================
# CONFIGURAÇÕES
# =========================
BASE_DIR = Path(__file__).resolve().parent
INPUT_FOLDER = BASE_DIR / "input_imagens"
OUTPUT_FOLDER = BASE_DIR / "output_ico"

SUPPORTED_EXTENSIONS = {
    ".png",
    ".webp",
    ".jpg",
    ".jpeg",
    ".bmp",
    ".tiff",
    ".tif",
    ".gif",
}

ICO_SIZES = [(256, 256), (128, 128), (64, 64), (32, 32), (16, 16)]


# =========================
# UTILITÁRIOS
# =========================
def ensure_directories() -> None:
    INPUT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


def list_supported_images(folder: Path) -> List[Path]:
    return sorted(
        [
            p for p in folder.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        ]
    )


def is_supported_image(file_path: Path) -> bool:
    return file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS


def unique_output_path(path: Path) -> Path:
    """
    Evita sobrescrever arquivos existentes.
    Exemplo:
    icone.ico
    icone_1.ico
    icone_2.ico
    """
    if not path.exists():
        return path

    counter = 1
    while True:
        new_path = path.with_name(f"{path.stem}_{counter}{path.suffix}")
        if not new_path.exists():
            return new_path
        counter += 1


def load_image(file_path: Path) -> Image.Image:
    """
    Abre a imagem e normaliza para RGBA.
    Se for animada, usa o primeiro frame.
    """
    img = Image.open(file_path)

    try:
        img.seek(0)
    except Exception:
        pass

    return img.convert("RGBA")


def prepare_square_canvas(img: Image.Image, canvas_size: int = 256) -> Image.Image:
    """
    Ajusta a imagem para um canvas quadrado transparente,
    preservando proporção e centralizando.
    """
    source = img.copy()
    source.thumbnail((canvas_size, canvas_size), Image.LANCZOS)

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    x = (canvas_size - source.width) // 2
    y = (canvas_size - source.height) // 2
    canvas.paste(source, (x, y), source)

    return canvas


# =========================
# PROCESSAMENTO
# =========================
def gerar_ico_arquivo(file_path: Path, output_base: Path) -> None:
    print(f"Processando: {file_path.name}")

    img = load_image(file_path)
    prepared = prepare_square_canvas(img, canvas_size=256)

    ico_path = output_base / f"{file_path.stem}.ico"
    ico_path = unique_output_path(ico_path)

    prepared.save(
        ico_path,
        format="ICO",
        sizes=ICO_SIZES
    )

    print(f"[OK] ICO gerado: {ico_path}")


def process_files(files: List[Path], output_base: Path) -> None:
    if not files:
        print("\n[INFO] Nenhuma imagem válida encontrada.")
        return

    output_base.mkdir(parents=True, exist_ok=True)

    print("")
    print("======================================")
    print(" GERADOR DE ICO EM LOTE ")
    print("======================================")
    print(f"Saída base: {output_base.resolve()}")
    print(f"Arquivos encontrados: {len(files)}")
    print("")

    success = 0
    fail = 0

    for file_path in files:
        try:
            gerar_ico_arquivo(file_path, output_base)
            success += 1
        except Exception as exc:
            print(f"[ERRO] Falha ao gerar ICO para {file_path.name}: {exc}")
            fail += 1

    print("")
    print("======================================")
    print(" RESULTADO ")
    print("======================================")
    print(f"Sucesso: {success}")
    print(f"Falhas : {fail}")
    print("Processamento finalizado.")


# =========================
# MODOS DE USO
# =========================
def ask_single_file() -> Path | None:
    path_text = input("\nDigite o caminho completo da imagem: ").strip().strip('"')
    if not path_text:
        print("[INFO] Nenhum caminho informado.")
        return None

    file_path = Path(path_text)

    if not file_path.exists():
        print("[ERRO] Arquivo não encontrado.")
        return None

    if not is_supported_image(file_path):
        print(f"[ERRO] Arquivo não suportado: {file_path.name}")
        return None

    return file_path


def ask_multiple_files() -> List[Path]:
    print("\nCole os caminhos completos das imagens, um por linha.")
    print("Quando terminar, pressione ENTER em linha vazia.\n")

    files: List[Path] = []

    while True:
        line = input().strip().strip('"')
        if not line:
            break

        file_path = Path(line)

        if not file_path.exists():
            print(f"[IGNORADO] Não encontrado: {file_path}")
            continue

        if not is_supported_image(file_path):
            print(f"[IGNORADO] Não suportado: {file_path}")
            continue

        files.append(file_path)

    return files


def process_default_input_folder() -> None:
    files = list_supported_images(INPUT_FOLDER)

    if not files:
        print(f"\n[INFO] Nenhuma imagem encontrada em: {INPUT_FOLDER.resolve()}")
        print("Adicione arquivos na pasta input_imagens e execute novamente.")
        return

    process_files(files, OUTPUT_FOLDER)


def process_custom_folder() -> None:
    path_text = input("\nDigite o caminho completo da pasta com imagens: ").strip().strip('"')

    if not path_text:
        print("[INFO] Nenhuma pasta informada.")
        return

    folder = Path(path_text)

    if not folder.exists():
        print("[ERRO] Pasta não encontrada.")
        return

    if not folder.is_dir():
        print("[ERRO] O caminho informado não é uma pasta.")
        return

    files = list_supported_images(folder)

    if not files:
        print("[INFO] Nenhuma imagem suportada encontrada nessa pasta.")
        return

    custom_output = OUTPUT_FOLDER / folder.name
    process_files(files, custom_output)


def menu() -> None:
    ensure_directories()

    while True:
        print("\n======================================")
        print(" GERADOR DE ICO EM LOTE ")
        print("======================================")
        print("1 - Gerar ICO de uma imagem")
        print("2 - Gerar ICO de várias imagens")
        print("3 - Gerar ICO de tudo da pasta input_imagens")
        print("4 - Gerar ICO de todas as imagens de outra pasta")
        print("0 - Sair")
        print("======================================")
        print(f"Entrada padrão: {INPUT_FOLDER.resolve()}")
        print(f"Saída padrão  : {OUTPUT_FOLDER.resolve()}")

        option = input("\nEscolha uma opção: ").strip()

        if option == "1":
            file_path = ask_single_file()
            if file_path:
                process_files([file_path], OUTPUT_FOLDER)

        elif option == "2":
            files = ask_multiple_files()
            if files:
                process_files(files, OUTPUT_FOLDER)
            else:
                print("[INFO] Nenhum arquivo válido informado.")

        elif option == "3":
            process_default_input_folder()

        elif option == "4":
            process_custom_folder()

        elif option == "0":
            print("\nEncerrado.")
            break

        else:
            print("\n[ERRO] Opção inválida.")


def main() -> None:
    menu()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[INFO] Execução interrompida pelo usuário.")
        sys.exit(0)