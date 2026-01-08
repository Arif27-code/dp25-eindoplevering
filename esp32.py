from machine import Pin
import time

# pinnen instellen
tilt = Pin(40, Pin.IN, Pin.PULL_UP)
rood = Pin(5, Pin.OUT)
geel = Pin(4, Pin.OUT)
groen = Pin(2, Pin.OUT)

rood.value(0); geel.value(0); groen.value(0)

# tijden (seconden)
start_groen_tijd = 1.0
geel_tijd = 1.0
rood_tijd = 3.0

# trillen-detectie
max_wissel_tijd = 0.20
trillen_stop_tijd = 0.40

laatste_status = tilt.value()
laatste_wissel_ms = time.ticks_ms()

trillen_actief = False
trillen_start = 0
laatste_tril_wissel_ms = laatste_wissel_ms

huidige_kleur = "groen"
vorige_kleur = "groen"   # <-- logging

def zet_lampen(kleur):
    if kleur == "groen":
        rood.value(0); geel.value(0); groen.value(1)
    elif kleur == "geel":
        rood.value(0); geel.value(1); groen.value(0)
    else:
        rood.value(1); geel.value(0); groen.value(0)

start_ms = time.ticks_ms()

while True:
    nu_ms = time.ticks_ms()
    status = tilt.value()

    # eerste seconde altijd groen
    if (time.ticks_diff(nu_ms, start_ms) / 1000) < start_groen_tijd:
        huidige_kleur = "groen"
    else:
        # status veranderd?
        if status != laatste_status:
            dt = time.ticks_diff(nu_ms, laatste_wissel_ms) / 1000
            laatste_wissel_ms = nu_ms

            if dt <= max_wissel_tijd:
                if not trillen_actief:
                    trillen_actief = True
                    trillen_start = nu_ms
                laatste_tril_wissel_ms = nu_ms

            laatste_status = status
        else:
            if trillen_actief:
                stil_tijd = time.ticks_diff(nu_ms, laatste_tril_wissel_ms) / 1000
                if stil_tijd >= trillen_stop_tijd:
                    trillen_actief = False

        # logica: lange trilling = kleur lock
        if trillen_actief:
            trillen_s = time.ticks_diff(nu_ms, trillen_start) / 1000
            if trillen_s >= rood_tijd:
                huidige_kleur = "rood"
            elif trillen_s >= geel_tijd and huidige_kleur != "rood":
                huidige_kleur = "geel"

    # 🔹 LOGGING (alleen bij verandering)
    if huidige_kleur != vorige_kleur:
        print("STATUS:", vorige_kleur, "→", huidige_kleur)
        vorige_kleur = huidige_kleur

    zet_lampen(huidige_kleur)
    time.sleep_ms(20)
