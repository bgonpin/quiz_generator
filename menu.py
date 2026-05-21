import sys
import subprocess
from colorama import init, Fore, Style

# Inicializar colorama
init(autoreset=True)

def mostrar_menu():
    print(Fore.CYAN + Style.BRIGHT + "╔══════════════════════════════════════════╗")
    print(Fore.CYAN + Style.BRIGHT + "║" + Fore.YELLOW + "       GESTOR DE PREGUNTAS TEST           " + Fore.CYAN + "║")
    print(Fore.CYAN + Style.BRIGHT + "╚══════════════════════════════════════════╝")
    print()
    print(Fore.GREEN + "  1. " + Fore.WHITE + "Generación Automática (LLM)")
    print(Fore.GREEN + "  2. " + Fore.WHITE + "Inserción Manual (GUI PySide6)")
    print(Fore.GREEN + "  3. " + Fore.WHITE + "Simulador de Examen (GUI PySide6)")
    print(Fore.RED + "  4. " + Fore.WHITE + "Salir")
    print()

def main():
    while True:
        mostrar_menu()
        opcion = input(Fore.YELLOW + "Elige una opción [1-4]: " + Style.RESET_ALL).strip()
        
        if opcion == "1":
            print(Fore.MAGENTA + "\nIniciando generador automático...\n")
            subprocess.run([sys.executable, "main.py"])
            break
        elif opcion == "2":
            print(Fore.MAGENTA + "\nAbriendo interfaz gráfica de inserción...\n")
            subprocess.run([sys.executable, "manual_gui.py"])
            break
        elif opcion == "3":
            print(Fore.MAGENTA + "\nAbriendo simulador de examen...\n")
            subprocess.run([sys.executable, "exam_gui.py"])
            break
        elif opcion == "4":
            print(Fore.GREEN + "\n¡Hasta luego!\n")
            break
        else:
            print(Fore.RED + "\nOpción no válida. Inténtalo de nuevo.\n")

if __name__ == "__main__":
    main()
