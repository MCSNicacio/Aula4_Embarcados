from machine import Pin, PWM, ADC
import utime

# --- Configuração PWM em GPIO0 ---
pwm_pin = Pin(0)
pwm = PWM(pwm_pin)
pwm.freq(1000)        # frequência inicial = 1 kHz
pwm.duty_u16(32768)   # duty inicial = 50%

# --- Probe em GPIO2 ---
probe = Pin(2, Pin.IN)

# --- Joystick ---
adc_x = ADC(Pin(27))  # eixo X -> frequência
adc_y = ADC(Pin(26))  # eixo Y -> duty

# --- Botões A (GPIO5) e B (GPIO6) ---
btnA = Pin(5, Pin.IN, Pin.PULL_UP)
btnB = Pin(6, Pin.IN, Pin.PULL_UP)

# --- Variáveis globais ---
freq = 1000
duty = 50

# --- Função para medir PWM ---
def medir_pwm(pin, timeout=1000000):
    t0 = utime.ticks_us()
    while pin.value() == 0:  # espera borda de subida
        if utime.ticks_diff(utime.ticks_us(), t0) > timeout:
            return None, None
    t1 = utime.ticks_us()
    while pin.value() == 1:
        if utime.ticks_diff(utime.ticks_us(), t0) > timeout:
            return None, None
    t2 = utime.ticks_us()
    while pin.value() == 0:
        if utime.ticks_diff(utime.ticks_us(), t0) > timeout:
            return None, None
    t3 = utime.ticks_us()
    periodo = utime.ticks_diff(t3, t1)
    ton = utime.ticks_diff(t2, t1)
    freq_m = 1000000 / periodo
    duty_m = (ton / periodo) * 100
    return freq_m, duty_m

# --- Loop principal ---
while True:
    # --- Joystick ---
    val_x = adc_x.read_u16()
    val_y = adc_y.read_u16()

    # Mapear eixo X para frequência (100 Hz a 10 kHz)
    freq = int(100 + (val_x / 65535) * (10000 - 100))

    # Mapear eixo Y para duty (0 a 100 %)
    duty = int((val_y / 65535) * 100)

    # Ajuste fino pelos botões
    if btnA.value() == 0:  # Botão A incrementa duty
        duty = min(100, duty + 1)
    if btnB.value() == 0:  # Botão B decrementa duty
        duty = max(0, duty - 1)

    # Atualiza PWM
    pwm.freq(freq)
    pwm.duty_u16(int(duty * 65535 / 100))

    # Mede no probe
    freq_m, duty_m = medir_pwm(probe)

    # --- Imprime no terminal ---
    print(f"Freq set: {freq} Hz | Duty set: {duty} %")
    if freq_m and duty_m:
        print(f"Freq med: {int(freq_m)} Hz | Duty med: {int(duty_m)} %")
    else:
        print("Medindo...")

    print("-" * 40)  # separador
    utime.sleep(0.5)
