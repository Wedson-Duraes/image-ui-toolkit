from pathlib import Path
from PIL import Image
import shutil
import sys

# =========================
# CONFIGURAÇÕES PADRÃO
# =========================
BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "input_imagens"
OUTPUT_DIR = BASE_DIR / "output_png"

EXTENSOES_SUPORTADAS = {
    ".webp",
    ".jpg",
    ".jpeg",
    ".bmp",
    ".tiff",
    ".tif",
    ".gif",
    ".png",
}


def garantir_pastas() -> None:
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def listar_imagens_pasta(pasta: Path) -> list[Path]:
    arquivos = []
    for arquivo in pasta.iterdir():
        if arquivo.is_file() and arquivo.suffix.lower() in EXTENSOES_SUPORTADAS:
            arquivos.append(arquivo)
    return sorted(arquivos)


def nome_saida_unico(destino: Path) -> Path:
    """
    Evita sobrescrever arquivos existentes.
    Exemplo:
    imagem.png
    imagem_1.png
    imagem_2.png
    """
    if not destino.exists():
        return destino

    contador = 1
    while True:
        novo_destino = destino.with_name(f"{destino.stem}_{contador}{destino.suffix}")
        if not novo_destino.exists():
            return novo_destino
        contador += 1


def converter_imagem_para_png(origem: Path, pasta_saida: Path) -> tuple[bool, str]:
    try:
        destino = pasta_saida / f"{origem.stem}.png"
        destino = nome_saida_unico(destino)

        # Se já for PNG, apenas copia mantendo nome de saída único
        if origem.suffix.lower() == ".png":
            shutil.copy2(origem, destino)
            return True, f"[COPIADO PNG] {origem.name} -> {destino.name}"

        with Image.open(origem) as img:
            # Trata imagens animadas pegando o primeiro frame
            try:
                img.seek(0)
            except Exception:
                pass

            # Preserva transparência quando existir
            if img.mode in ("RGBA", "LA"):
                img_convertida = img.convert("RGBA")
            elif img.mode == "P":
                # Paleta pode ter transparência
                img_convertida = img.convert("RGBA")
            else:
                img_convertida = img.convert("RGB")

            img_convertida.save(destino, format="PNG")

        return True, f"[OK] {origem.name} -> {destino.name}"

    except Exception as e:
        return False, f"[FALHA] {origem.name} -> {e}"


def converter_lista(arquivos: list[Path], pasta_saida: Path) -> None:
    if not arquivos:
        print("\n[INFO] Nenhuma imagem encontrada para converter.")
        return

    pasta_saida.mkdir(parents=True, exist_ok=True)

    convertidos = 0
    falhas = 0

    print("\n=== PROCESSANDO ===")
    for arquivo in arquivos:
        ok, mensagem = converter_imagem_para_png(arquivo, pasta_saida)
        print(mensagem)
        if ok:
            convertidos += 1
        else:
            falhas += 1

    print("\n=== RESUMO ===")
    print(f"Total processado: {len(arquivos)}")
    print(f"Sucesso:          {convertidos}")
    print(f"Falhas:           {falhas}")
    print(f"Saída:            {pasta_saida}")


def modo_pasta_input() -> None:
    arquivos = listar_imagens_pasta(INPUT_DIR)

    if not arquivos:
        print(f"\n[INFO] A pasta de entrada está vazia: {INPUT_DIR}")
        print("Coloque suas imagens nela e rode o script novamente.")
        return

    print(f"\n[INFO] Encontradas {len(arquivos)} imagem(ns) em:")
    print(INPUT_DIR)
    converter_lista(arquivos, OUTPUT_DIR)


def pedir_caminho_arquivo() -> Path | None:
    caminho = input("\nDigite o caminho completo da imagem: ").strip().strip('"')

    if not caminho:
        print("[INFO] Nenhum caminho informado.")
        return None

    arquivo = Path(caminho)

    if not arquivo.exists():
        print("[ERRO] Arquivo não encontrado.")
        return None

    if not arquivo.is_file():
        print("[ERRO] O caminho informado não é um arquivo.")
        return None

    if arquivo.suffix.lower() not in EXTENSOES_SUPORTADAS:
        print(f"[ERRO] Extensão não suportada: {arquivo.suffix}")
        return None

    return arquivo


def pedir_varios_arquivos() -> list[Path]:
    print("\nCole os caminhos completos das imagens, um por linha.")
    print("Quando terminar, pressione ENTER em uma linha vazia.\n")

    arquivos = []

    while True:
        linha = input().strip().strip('"')
        if not linha:
            break

        arquivo = Path(linha)

        if not arquivo.exists():
            print(f"[IGNORADO] Não encontrado: {arquivo}")
            continue

        if not arquivo.is_file():
            print(f"[IGNORADO] Não é arquivo: {arquivo}")
            continue

        if arquivo.suffix.lower() not in EXTENSOES_SUPORTADAS:
            print(f"[IGNORADO] Extensão não suportada: {arquivo.name}")
            continue

        arquivos.append(arquivo)

    return arquivos


def modo_arquivo_unico() -> None:
    arquivo = pedir_caminho_arquivo()
    if not arquivo:
        return
    converter_lista([arquivo], OUTPUT_DIR)


def modo_varios_arquivos() -> None:
    arquivos = pedir_varios_arquivos()
    if not arquivos:
        print("[INFO] Nenhum arquivo válido informado.")
        return
    converter_lista(arquivos, OUTPUT_DIR)


def modo_pasta_escolhida() -> None:
    caminho = input("\nDigite o caminho completo da pasta com imagens: ").strip().strip('"')

    if not caminho:
        print("[INFO] Nenhuma pasta informada.")
        return

    pasta = Path(caminho)

    if not pasta.exists():
        print("[ERRO] Pasta não encontrada.")
        return

    if not pasta.is_dir():
        print("[ERRO] O caminho informado não é uma pasta.")
        return

    arquivos = listar_imagens_pasta(pasta)

    if not arquivos:
        print("[INFO] Nenhuma imagem suportada encontrada nessa pasta.")
        return

    subpasta_saida = OUTPUT_DIR / pasta.name
    converter_lista(arquivos, subpasta_saida)


def menu() -> None:
    garantir_pastas()

    while True:
        print("\n==============================")
        print(" CONVERSOR DE IMAGENS PARA PNG")
        print("==============================")
        print("1 - Converter uma imagem")
        print("2 - Converter várias imagens")
        print("3 - Converter tudo da pasta input_imagens")
        print("4 - Converter todas as imagens de outra pasta")
        print("0 - Sair")
        print("==============================")
        print(f"Entrada padrão: {INPUT_DIR}")
        print(f"Saída padrão:   {OUTPUT_DIR}")

        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "1":
            modo_arquivo_unico()
        elif opcao == "2":
            modo_varios_arquivos()
        elif opcao == "3":
            modo_pasta_input()
        elif opcao == "4":
            modo_pasta_escolhida()
        elif opcao == "0":
            print("\nEncerrado.")
            break
        else:
            print("\n[ERRO] Opção inválida.")


if __name__ == "__main__":
    try:
        menu()
    except KeyboardInterrupt:
        print("\n\n[INFO] Execução interrompida pelo usuário.")
        sys.exit(0)