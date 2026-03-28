import sys
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageFilter, ImageEnhance

# =========================
# CONFIGURAÇÕES
# =========================
BASE_DIR = Path(__file__).resolve().parent
INPUT_FOLDER = BASE_DIR / "input_imagens"
OUTPUT_FOLDER = BASE_DIR / "output_icons"

# Extensões suportadas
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

# Glow roxo
GLOW_COLOR = (189, 147, 249)

# Tamanhos de exportação
EXPORT_SIZES = [64, 128, 256]

# Padding extra na arte original antes das exportações
BASE_PADDING = 40

# Threshold para remoção de fundo preto/quase preto
BLACK_THRESHOLD = 35

# Ativar remoção automática de fundo preto
REMOVE_BLACK_BACKGROUND = True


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


def load_image(file_path: Path) -> Image.Image:
    """
    Abre a imagem e normaliza para RGBA.
    Se for animada (ex: GIF), usa o primeiro frame.
    """
    img = Image.open(file_path)

    try:
        img.seek(0)
    except Exception:
        pass

    return img.convert("RGBA")


def remove_near_black_background(img: Image.Image, threshold: int = BLACK_THRESHOLD) -> Image.Image:
    """
    Remove pixels quase pretos, transformando-os em transparentes.
    Ideal para ícones com fundo preto sólido.
    """
    rgba = img.convert("RGBA")
    pixels = rgba.load()

    width, height = rgba.size
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if r < threshold and g < threshold and b < threshold:
                pixels[x, y] = (r, g, b, 0)

    return rgba


def trim_transparent_edges(img: Image.Image) -> Image.Image:
    """
    Recorta apenas a área útil da imagem, ignorando transparência externa.
    """
    bbox = img.getbbox()
    if bbox:
        return img.crop(bbox)
    return img


def add_padding_and_center(img: Image.Image, padding: int = BASE_PADDING) -> Image.Image:
    """
    Cria uma área quadrada transparente, centralizando a arte com padding.
    """
    img = trim_transparent_edges(img)

    new_size = max(img.width, img.height) + (padding * 2)
    canvas = Image.new("RGBA", (new_size, new_size), (0, 0, 0, 0))

    x = (new_size - img.width) // 2
    y = (new_size - img.height) // 2
    canvas.paste(img, (x, y), img)

    return canvas


def resize_with_proportion(img: Image.Image, target_size: int) -> Image.Image:
    """
    Redimensiona preservando proporção e centraliza num canvas quadrado transparente.
    """
    source = img.copy()
    source.thumbnail((target_size, target_size), Image.LANCZOS)

    canvas = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    x = (target_size - source.width) // 2
    y = (target_size - source.height) // 2
    canvas.paste(source, (x, y), source)

    return canvas


def create_glow(
    img: Image.Image,
    glow_color: Tuple[int, int, int] = GLOW_COLOR,
    blur_radius: int = 12
) -> Image.Image:
    """
    Cria glow externo usando o canal alpha da imagem.
    """
    alpha = img.getchannel("A")
    blurred_alpha = alpha.filter(ImageFilter.GaussianBlur(blur_radius))

    glow_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    glow_pixels = glow_layer.load()
    alpha_pixels = blurred_alpha.load()

    width, height = img.size
    for y in range(height):
        for x in range(width):
            a = alpha_pixels[x, y]
            if a > 0:
                glow_pixels[x, y] = (*glow_color, a)

    base = Image.new("RGBA", img.size, (0, 0, 0, 0))
    base = Image.alpha_composite(base, glow_layer)
    base = Image.alpha_composite(base, img)

    return base


def create_hover(img: Image.Image, brightness_factor: float = 1.20) -> Image.Image:
    """
    Cria versão hover aumentando levemente o brilho sem perder transparência.
    """
    rgb = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rgb = Image.alpha_composite(rgb, img)

    enhancer = ImageEnhance.Brightness(rgb)
    hover = enhancer.enhance(brightness_factor)

    return hover


def save_image(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


def is_supported_image(file_path: Path) -> bool:
    return file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS


# =========================
# PROCESSAMENTO
# =========================
def process_image(file_path: Path, output_base: Path) -> None:
    print(f"Processando: {file_path.name}")

    original = load_image(file_path)

    # Remove fundo preto, se necessário
    if REMOVE_BLACK_BACKGROUND:
        original = remove_near_black_background(original)

    # Base padronizada
    base = add_padding_and_center(original, BASE_PADDING)

    # Versões principais em resolução base
    clean_base = base
    glow_base = create_glow(base)
    hover_base = create_hover(base)

    stem = file_path.stem

    # Pasta por ícone
    icon_output_dir = output_base / stem
    icon_output_dir.mkdir(parents=True, exist_ok=True)

    # Salva originais padronizados
    save_image(clean_base, icon_output_dir / f"{stem}_clean.png")
    save_image(glow_base, icon_output_dir / f"{stem}_glow.png")
    save_image(hover_base, icon_output_dir / f"{stem}_hover.png")

    # Exporta múltiplos tamanhos
    for size in EXPORT_SIZES:
        clean_resized = resize_with_proportion(clean_base, size)
        glow_resized = resize_with_proportion(glow_base, size)
        hover_resized = resize_with_proportion(hover_base, size)

        save_image(clean_resized, icon_output_dir / f"{stem}_clean_{size}.png")
        save_image(glow_resized, icon_output_dir / f"{stem}_glow_{size}.png")
        save_image(hover_resized, icon_output_dir / f"{stem}_hover_{size}.png")

    print(f"Concluído: {file_path.name}")


def process_images(files: List[Path], output_base: Path) -> None:
    if not files:
        print("\n[INFO] Nenhuma imagem válida encontrada.")
        return

    print("")
    print("======================================")
    print(" TRATAMENTO DE IMAGENS PARA UI ")
    print("======================================")
    print(f"Saída base: {output_base.resolve()}")
    print(f"Arquivos encontrados: {len(files)}")
    print("")

    success = 0
    fail = 0

    for file_path in files:
        try:
            process_image(file_path, output_base)
            success += 1
        except Exception as exc:
            print(f"Erro ao processar {file_path.name}: {exc}")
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

    process_images(files, OUTPUT_FOLDER)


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
    process_images(files, custom_output)


def menu() -> None:
    ensure_directories()

    while True:
        print("\n======================================")
        print(" TRATAMENTO DE IMAGENS PARA UI ")
        print("======================================")
        print("1 - Processar uma imagem")
        print("2 - Processar várias imagens")
        print("3 - Processar tudo da pasta input_imagens")
        print("4 - Processar todas as imagens de outra pasta")
        print("0 - Sair")
        print("======================================")
        print(f"Entrada padrão: {INPUT_FOLDER.resolve()}")
        print(f"Saída padrão  : {OUTPUT_FOLDER.resolve()}")

        option = input("\nEscolha uma opção: ").strip()

        if option == "1":
            file_path = ask_single_file()
            if file_path:
                process_images([file_path], OUTPUT_FOLDER)

        elif option == "2":
            files = ask_multiple_files()
            if files:
                process_images(files, OUTPUT_FOLDER)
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