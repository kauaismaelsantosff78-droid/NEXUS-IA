from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from datetime import datetime

console = Console()

NOME = "NEXUS AI"
VERSAO = "1.0"

def iniciar():
    console.clear()
    console.print(
        Panel(
            "[bold cyan]NEXUS AI[/bold cyan]\n"
            "[white]Sua inteligência artificial pessoal[/white]\n"
            f"[dim]Versão {VERSAO}[/dim]",
            border_style="bright_blue",
            padding=1
        )
    )

    console.print("[green]Sistema iniciado com sucesso![/green]\n")
    console.print("[dim]Digite /ajuda para ver os comandos.[/dim]\n")

def responder(msg):
    texto = msg.lower().strip()

    if texto == "/ajuda":
        return "Comandos: /ajuda, /hora, /sobre, /sair"

    if texto == "/hora":
        return datetime.now().strftime("Agora são %H:%M:%S")

    if texto == "/sobre":
        return "Sou a NEXUS AI, sua inteligência artificial pessoal."

    if texto in ["oi", "olá", "ola", "eae"]:
        return "Olá! Estou pronta. O que vamos fazer hoje?"

    if texto == "/sair":
        return None

    return "Ainda estou aprendendo! Em breve terei um cérebro mais avançado."

def main():
    iniciar()

    while True:
        msg = Prompt.ask("[bold cyan]VOCÊ[/bold cyan]")

        resposta = responder(msg)

        if resposta is None:
            console.print("[yellow]NEXUS AI encerrada. Até mais![/yellow]")
            break

        console.print(
            Panel(resposta, title="[cyan]NEXUS AI[/cyan]",
                  border_style="blue")
        )

if __name__ == "__main__":
    main()
