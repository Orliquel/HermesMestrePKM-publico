import time
import vgamepad as vg

gamepad = vg.VX360Gamepad()

print("Controle virtual conectado!")
print("A será pressionado repetidamente por 20 segundos.")

inicio = time.time()

while time.time() - inicio < 20:
    gamepad.press_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_A)
    gamepad.update()
    time.sleep(0.15)

    gamepad.release_button(button=vg.XUSB_BUTTON.XUSB_GAMEPAD_A)
    gamepad.update()
    time.sleep(0.15)

print("20 segundos concluídos.")
print("Controle permanecerá conectado por mais 40 segundos.")
time.sleep(40)