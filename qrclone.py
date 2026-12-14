#!/usr/bin/python3
import json
import subprocess
from pathlib import Path
import questionary as qq

sep = '\n' + '-'*10 + '>'

rclone = "rclone" # in linux
# rclone = "rclone.exe" # en Windows, supongo

idiomas = ('English', 'Español')
lang = "English" # por defecto

Español = {
    0: "Remoto",
    1: "Elige remoto o cambio de idioma",
    2: "=> Cambio de idioma",
    3: "=> Finalizar",
    4: "Elige idioma",
    5: "=> Ver archivos en este directorio",
    6: "Directorio",
    7: "=> Directorio padre",
    8: "=> Volver",
    9: "=> Descargar",
    10: "Selecciona directorio local\n> Escribe o <Tab> (Enter para actual)",
    11: "=> Borrar",
    12: "Archivo",
    13: "=> Subir 1 archivo a este directorio",
    14: "Selecciona archivo (empieza a escribir el nombre)\n> o pulsa <Tab>:\n",
    15: "¿Subir?",
    16: "Error al ejecutar rclone (código",
    17: "Pulsa Enter para continuar...",
    18: "=> Descargar al directorio:",
    19: "¿Borrar archivo?",
    20: "Voy a ajecutar:",
    21: "Confirma:",
}

English = {
    0: "Remote",
    1: "Chose remote or languaje change",
    2: "=> Change languaje",
    3: "=> Exit",
    4: "Chose languaje",
    5: "=> List files in this directory",
    6: "Directory",
    7: "=> Parent directory",
    8: "=> Back",
    9: "=> Download",
    10: "Select local folder\n> Write o <Tab> (Enter for current)",
    11: "=> Delete",
    12: "File",
    13: "=> Upload 1 file to this directory",
    14: "Select file (start writing the name)\n> or press <Tab>:\n",
    15: "Upload?:",
    16: "Error executing rclone (code",
    17: "Press Enter to continue...",
    18: "=> Download to the folder:",
    19: "Delete file?",
    20: "I am going to execute:",
    21: "Confirm:",
}

def limpia() -> None:
    print("\033[2J\033[H", end="")

def cambiar_idioma() -> None:
    global lang
    limpia()
    lang = qq.select(eval(lang)[4]+sep, qmark='>', choices=idiomas).ask()

def remotos() -> list:
    resultado = subprocess.run(
        [rclone, "listremotes"],
        capture_output=True,
        text=True,
        check=True,
    )
    return resultado.stdout.split()

def elige_remoto() -> str:
    opc = [eval(lang)[2]]
    opc.extend(remotos())
    opc.append(eval(lang)[3])
    limpia()
    return qq.select(eval(lang)[1]+sep, qmark='>', choices=opc).ask()

def estado_actual(remoto: str) -> tuple:
    resultado = subprocess.run(
        [rclone, "about", remoto],
        capture_output=True,
        text=True,
        check=True,
    )
    res = resultado.stdout.replace(' ','')
    res = res.replace('\n',' - ').replace(':',': ').replace('GiB',' GiB').replace('MiB',' MiB')
    return res

def directorios(remoto: str, direc:str) -> list:
    resultado = subprocess.run(
        [rclone, "lsf", remoto + direc],
        capture_output=True,
        text=True,
        check=True,
    )
    return [d for d in resultado.stdout.split('\n') if d and d[-1]=='/']

def subir_fich(remoto: str, direc: str, cabecera: str) -> None:
    res = qq.path(eval(lang)[14], qmark='>').ask()
    if not res.strip(): return
    fich = res.split('/')[-1]
    msg = f"{eval(lang)[15]}"
    subir = qq.confirm(msg, default=False, qmark='>').ask()
    if not subir: return
    try:
        resultado = subprocess.run(
            [rclone, "copyto", res, f"{remoto}{direc}{fich}"],
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"{eval(lang)[16]} ({e.returncode}):")
        print("stderr:", e.stderr)
        input(eval(lang)[17])

def descargar_fich(remoto: str, direc: str, cabecera: str, fich: str) -> None:
    res = qq.path(eval(lang)[10], only_directories=True, qmark='>').ask().strip()
    destino = f'{Path.cwd()}/{res}' + ('/' if res else '')
    msg = f"{eval(lang)[18]}\n> {destino}"
    descargar = qq.confirm(msg, default=False, qmark='>').ask()
    if not descargar: return
    try:
        resultado = subprocess.run(
            [rclone, "copyto", f"{remoto}{direc}{fich}", f"{destino}{fich}"],
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"{eval(lang)[16]} ({e.returncode}):")
        print("stderr:", e.stderr)
        input(eval(lang)[17])

def borrar_fich(remoto: str, direc: str, cabecera: str, fich: str) -> None:
    msg = f"{eval(lang)[20]}\n> rclone deletefile {remoto}{direc}{fich}\n> {eval(lang)[21]}"
    # ~ borrar = qq.confirm(eval(lang)[19], default=False, qmark='>').ask()
    borrar = qq.confirm(msg, default=False, qmark='>').ask()
    if not borrar: return
    try:
        resultado = subprocess.run(
            [rclone, "deletefile", f"{remoto}{direc}{fich}"],
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"{eval(lang)[16]} ({e.returncode}):")
        print("stderr:", e.stderr)
        input(eval(lang)[17])

def usar_fich(remoto: str, direc: str, fich: str, _cabecera: str) -> None:
    cabecera = f"{_cabecera}\n" + \
               f"> {eval(lang)[12]}: {fich}"
    opc = [eval(lang)[8]] # Volver
    opc.extend([eval(lang)[9], eval(lang)[11]]) # Descargar, Borrar
    opc.append(eval(lang)[3]) # Finalizar
    limpia()
    res = qq.select(cabecera+sep, choices=opc, qmark='>').ask()
    if res == eval(lang)[8]: return
    if res == eval(lang)[3]: exit()
    if res == eval(lang)[9]: descargar_fich(remoto, direc, cabecera, fich)
    elif res == eval(lang)[11]: borrar_fich(remoto, direc, cabecera, fich)

def ver_ficheros(remoto: str, direc: str, cabecera: str) -> None:
    while True:
        resultado = subprocess.run(
            [rclone, "lsjson", remoto + direc],
            capture_output=True,
            text=True,
            check=True,
        )
        archivos = json.loads(resultado.stdout)
        nombres = []
        tamanos = []
        for item in archivos:
            if item["IsDir"] == False:
                nombres.append(item["Path"])
                tamanos.append(str(item["Size"]))
        long_max = len(max(tamanos, key=len)) if len(tamanos) > 0 else 0
        opc = [eval(lang)[8]] # Volver
        opc.append(eval(lang)[13]) # Subir
        opc.extend([f"{t.rjust(long_max)} {n}" for t,n in zip(tamanos, nombres)])
        opc.append(eval(lang)[3]) # Finalizar
        limpia()
        res = qq.select(cabecera+sep, choices=opc, qmark='>').ask()
        if res == eval(lang)[3]: exit()
        if res == eval(lang)[8]: return
        if res == eval(lang)[13]: subir_fich(remoto, direc, cabecera) # Subir
        else:
            fich = res.split()[1]
            usar_fich(remoto, direc, fich, cabecera)

def operar_direc(remoto: str) -> None:
    dir_actual = '/'
    while True:
        estado = estado_actual(remoto)
        cabecera = f"{eval(lang)[0]}: {remoto}\n" + \
                   f"> {estado}\n" + \
                   f"> {eval(lang)[6]}: {dir_actual}"
        opc = [eval(lang)[8], eval(lang)[5], eval(lang)[7], eval(lang)[13]]
        #      Volver         Ver            Dir padre      Subir
        opc.extend(directorios(remoto, dir_actual))
        opc.append(eval(lang)[3]) # Finalizar
        limpia()
        res = qq.select(cabecera+sep, choices=opc, qmark='>').ask()
        if res == eval(lang)[3]: exit()
        if res == eval(lang)[8]: return
        if res == eval(lang)[5]:
            ver_ficheros(remoto, dir_actual, cabecera) # ver ficheros
            continue
        elif res == eval(lang)[7]: # directorio padre
            if dir_actual != '/':
                lista_dirs = dir_actual.split('/')
                dir_actual = '/'.join(lista_dirs[:-2])
                if dir_actual != '/': dir_actual += '/'
        elif res == eval(lang)[13]: # subir fichero
            subir_fich(remoto, dir_actual, cabecera)
        else: dir_actual += res # cambiar directorio

def main():
    while True:
        remoto = elige_remoto()
        if remoto == eval(lang)[3]: exit()
        if remoto == eval(lang)[2]: cambiar_idioma()
        else: operar_direc(remoto)

if __name__ == '__main__':
    main()

