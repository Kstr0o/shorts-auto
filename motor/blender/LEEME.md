# Shorts en Blender (biblioteca de mecanismos)

Imagen 3D de verdad (metal, cristal, luz, sombras) para los Y si de los dos Laboratorios. Pedido del dueño el 8/12: "mil veces
mejor el 3D". La voz, la música, los subtítulos y los rótulos son los de siempre (`render.py`); solo cambia la imagen.

Se pinta en GitHub con Cycles en CPU, repartido en 20 máquinas (`.github/workflows/blender3d.yml`). Medido el 8/12: unos 47 s
por fotograma con 32 muestras, es decir, 35-40 min por Short de 30 s. Si Blender falla, el episodio sale con el render 2D.

## Cómo se escribe un episodio en Blender

Un Y si normal (mismo formato, mismas reglas de `lote/README.md`: gancho, cierre en bucle, `idiomas` de un solo idioma)
con dos cosas más:

```json
{"n": 130, "serie": "ysi", "idiomas": ["en"], "blender": {"mecanismo": "cerradura"},
 "escenas": [
  {"fondo": "lab", "b3d": {"accion": "puerta"},
   "capas": [{"t": "escenario", "lugar": "calle", "hora": "tarde"}, ...,
             {"t": "cartel", "texto": {"en": "ONLY YOURS?"}, "y": 590, "tam": 80, "fija": true}],
   "texto": {"en": "Why does your key only open your own door?"}, ...}]}
```

- `blender.mecanismo`: uno de la lista de abajo. Opciones del mecanismo van en el mismo objeto (`"oceanos": false`...).
- `b3d.accion` en CADA escena: qué se ve en esa frase. Igual que el `dibujo`: literal a lo que dice la frase.
- `capas` se escriben igual que siempre: son el plan B en 2D si Blender falla. Encima de la imagen 3D solo se ponen los
  rótulos (`cartel`, `chip`, `contador`, `texto`), así que los datos y la pregunta del medio siguen saliendo.
- Elegir el tema PARA el mecanismo: un "Why...?" de llaves con `cerradura`, de bicis o relojes con `engranajes`, etc.
  Si el tema necesita un mecanismo que no existe, se escribe uno nuevo en `mecanismos/` (y se prueba, ver abajo) o el
  episodio va en 2D.
- Comprobar: `python3 motor/blender/validar.py episodios/ysiNNN.json` (sin Blender) hasta `OK`.
- Como mucho 12 episodios en Blender por lote (20 trozos x 12 = 240 de los 256 trabajos que deja GitHub), al final de la cola de su idioma.

## Mecanismos

`python3 motor/blender/validar.py` lista todos con sus acciones. Hoy:

| Mecanismo | Para temas de | Acciones |
|---|---|---|
| `cerradura` | llaves, cerraduras, seguridad, combinaciones | puerta, puerta_cerca, por_dentro, bloqueado, entra_llave, gira, llave_mala, muchas_llaves |
| `engranajes` | marchas de la bici, cajas de cambios, relojes, fuerza contra velocidad | general, grande, pequeno, dientes, parado, rapido (`vel`), lejos |
| `bombilla` | luz, electricidad, resistencia, calor, por qué se funden | apagada, enciende, filamento, calor, se_funde, rota |
| `cremallera` | cremalleras, ganchos, cosas que encajan | general, cierra, abre (`desde`/`hasta`), dientes, por_dentro, tirar, lejos; opcion `cursor` |
| `planeta` | la Tierra, la Luna, el espacio (y si... sin océanos, Luna más cerca, planeta helado) | general, de_cerca, luna, luna_cerca, alejarse, noche, acercarse; opciones `oceanos`, `luna_dist`, `hielo` |
| `adn` | genes, herencia, clones, mutaciones | general, de_cerca, gira, se_abre, mutacion, lejos |
| `agujero_negro` | agujeros negros, gravedad, caer al espacio | general, de_cerca, gira, lejos, cae, horizonte, crece |
| `asteroide` | meteoritos, dinosaurios, impactos, defensa planetaria | general, de_cerca, gira, lejos, viaja, entra, choque, desvia |
| `atomo` | atomos, energia nuclear, de que esta hecho todo, el vacio | general, nucleo, electrones, excitado, se_parte, vacio |
| `bateria` | pilas, cargar el movil, baterias que se hinchan, energia | general, de_cerca, gira, lejos, carga, descarga, vacia, chispa, hinchada |
| `celula` | celulas, cuerpo humano por dentro, division, energia del cuerpo | general, de_cerca, gira, lejos, mitocondria, divide, nucleo |
| `chip` | ordenadores, procesadores, datos, calor de los aparatos | general, de_cerca, gira, lejos, arriba, datos, calor, dentro |
| `cohete` | viajes espaciales, despegues, fases del cohete | general, de_cerca, gira, lejos, bajo, motores, despega, sube, separa |
| `corazon` | latidos, ejercicio, sustos, la sangre | late, rapido, parado, de_cerca, sangre, electro, lejos |
| `dado` | azar, probabilidad, apuestas, suerte | general, de_cerca, gira, lejos, lanza, canto, muchos, lento |
| `diamante` | diamantes, presion, brillo, valor | general, de_cerca, gira, lejos, arcoiris, carbon, cae |
| `diente` | dientes, caries, dolor de muelas, esmalte | general, de_cerca, gira, lejos, corte, caries, dolor, brilla |
| `hielo` | derretir y congelar, agua, temperatura | general, de_cerca, gira, lejos, derrite, congela, charco, gotea |
| `hucha` | ahorrar, gastar, romper la hucha (canales de dinero) | general, de_cerca, gira, lejos, ahorra, agita, rompe, vacia |
| `iceberg` | icebergs, Titanic, deshielo, lo que no se ve | general, de_cerca, gira, lejos, debajo, derrite, parte, barco |
| `iman` | imanes, magnetismo, brujulas, atraer y repeler | general, de_cerca, gira, lejos, atrae, campo, repele |
| `monedas` | dinero, interes compuesto, inflacion, perderlo todo | general, de_cerca, gira, lejos, crece, encoge, llueven, una, cero |
| `movil` | moviles, notificaciones, bateria, pantallas rotas | general, de_cerca, gira, lejos, apagado, enciende, notificaciones, bateria, roto, vibra |
| `neurona` | el cerebro, nervios, pensar, reflejos | general, de_cerca, gira, lejos, senal, sinapsis, apagada, red |
| `ojo` | la vista, pupilas, parpadear, ceguera | general, de_cerca, gira, lejos, dilata, contrae, parpadea, mira, cerrado |
| `pulmones` | respirar, aguantar la respiracion, humo, altura | general, de_cerca, gira, lejos, respira, jadeo, humo, alveolos, aguanta |
| `reloj` | el tiempo, llegar tarde, parar el tiempo, medianoche | general, de_cerca, gira, lejos, deprisa, atras, parado, medianoche |
| `reloj_arena` | tiempo que se acaba, cuentas atras, esperar | general, de_cerca, gira, lejos, cae, vuelta, acaba, parado |
| `satelite` | satelites, GPS, senales, basura espacial | general, de_cerca, gira, lejos, paneles, senal, orbita, cae |
| `sistema_solar` | planetas, orbitas, alineaciones, escala del espacio | general, de_cerca, gira, lejos, arriba, tierra, saturno, jupiter, alineados, rapido |
| `sol` | el Sol, llamaradas, que pasaria si se apaga o crece | general, de_cerca, gira, lejos, llamarada, manchas, tierra, apaga, gigante |
| `tormenta` | rayos, truenos, lluvia, electricidad del cielo | general, de_cerca, gira, lejos, lluvia, rayo, relampagos, calma |
| `tornado` | tornados, viento, desastres | general, de_cerca, gira, lejos, bajo, se_forma, arrastra, escombros |
| `virus` | virus, contagios, defensas del cuerpo, vacunas | general, de_cerca, gira, lejos, ataca, multiplica, anticuerpos, muere |
| `volcan` | volcanes, erupciones, lava | general, de_cerca, gira, lejos, arriba, dormido, humea, erupcion, lava |

Biblioteca ampliada el 10/12 (30 temas nuevos). Casi todos heredan de `mecanismos/_base.py`, que les da las cámaras de
siempre: `general`, `de_cerca`, `gira`, `lejos`, `arriba`, `bajo` (y un ángulo propio para cada acción sin plano propio).
Fotos de muestra de cada acción: `blender -b -P motor/blender/muestras.py -- salida/ [mecanismo ...]` (360 px, rápido).

**Paleta del fondo** (`"blender": {"mecanismo": "...", "paleta": "lab"}`): `lab` azul de El Laboratorio (la de siempre),
`arctic` azul hielo para The Mad Maybe Lab, `ember` marrón y naranja para Historias Sin Blanca. Solo cambia el fondo y las
luces de estudio; los mecanismos con cielo propio (espacio, tormenta, tornado, iceberg...) no la usan.

Una escena puede repetir acción. El cierre en bucle se hace con la misma acción del principio (o `puerta_cerca` en la
cerradura, que termina en el plano del arranque).

## Rotulos de explicador (`llamada` y `capitulo`)

Para los Shorts "como funciona por dentro" (serie `cut`, episodios `cutNNN`) hay dos rotulos mas en `capas`:

- `{"t": "llamada", "pieza": "kp2", "texto": {"en": "Key pin"}, "sub": {"en": "a different length each"}, "lado": "izq", "y": 1300, "en": 0.1}`:
  tarjeta a un lado (`izq`/`der`, a la altura `y`) con una linea hasta la pieza, que la sigue aunque se mueva la camara.
  `pieza` es una de las `PIEZAS` del mecanismo (`validar.py` las lista); `dx`/`dy` corren el punto en pixeles.
  `pintar.py` guarda donde cae cada pieza en pantalla en `pos.json` (solo el primer trozo) y `montar.py` la dibuja.
- `{"t": "capitulo", "n": 2, "de": 5, "texto": {"en": "PIN STACKS"}}`: barras de progreso arriba y el nombre del paso.

Los subtitulos van abajo (`"y_sub": 1560` en cada escena) para no pisar los capitulos.

## Maquetas de ingeniería (canal A Deeper Look Into Engineering)

61 maquetas "cómo funciona por dentro" hechas el 10/12 (+5 de grandes obras el 11/12) (para un mes a 2 Shorts al día, de sobra). Son del canal de
ingeniería: **no se usan en los Y si** de los Laboratorios. Todas heredan de `mecanismos/_maqueta.py` (que hereda de
`_base.py`) y comparten:

- **Corte:** las carcasas tienen la mitad de delante abierta (cara cortada en naranja) en todas las acciones menos
  `general` y `lejos` (y las que la maqueta añada a `CERRADAS`); en `por_dentro` el corte baja de arriba abajo.
- **Despiece:** en `despiece` cada pieza principal se aparta en su dirección.
- **`PIEZAS`:** nombres de objetos con su texto, para los rótulos con línea que siguen a la pieza.
- **Cámaras:** las de siempre más planos propios. `ALEJA` (>1) aleja todas las cámaras de una maqueta grande y `CERCA`
  impide planos pegados (ninguna cámara a menos de `CERCA × TAM × ALEJA` del punto que mira, con lente 50).
- Antes de pintar: construir y recorrer todas las acciones sin pintar (un error en una maqueta para todo el lote de
  `muestras.py`). Ojo: `cil()` y `caja()` dejan el origen en 0,0,0; lo que se escale o gire en `animar()` se crea en el
  origen y luego se coloca con `.location`.

| Maqueta | Qué cuenta | Acciones | Piezas (rótulos) |
|---|---|---|---|
| `aerogenerador` | Aerogenerador (molino de viento de luz) con la gondola en corte | general, por_dentro, funciona, multiplicadora, generador, palas, orienta, despiece, de_cerca, gira, bajo, lejos | palas_eolica, buje, eje_lento, multiplicadora, eje_rapido, generador, gondola, torre |
| `airbag` | Airbag del volante | general, por_dentro, funciona, sensor, inflador, infla, desinfla, despiece, de_cerca, gira, lejos | volante_a, tapa_a, bolsa_aire, inflador, sensor_a, bola_sensor, cable_a |
| `altavoz` | Altavoz en corte | general, por_dentro, funciona, bobina, grave, agudo, iman, despiece, de_cerca, gira, lejos | cono_alt, bobina_movil, iman_alt, polo, suspension, arana, chasis, ondas |
| `amortiguador_masa` | Amortiguador de masa de un rascacielos (bola que frena el balanceo) | general, por_dentro, funciona, sin_bola, viento, bola, pistones, despiece, de_cerca, gira, lejos | torre_a, bola_a, cable_a, piston_a, planta_a, suelo_a |
| `amortiguador` | Amortiguador con muelle (suspension de coche) en corte | general, por_dentro, funciona, bache, muelle, aceite, sin_aceite, despiece, de_cerca, gira, lejos | muelle_s, vastago, piston_amort, aceite, tubo_amort, copela |
| `ascensor` | Ascensor en corte | general, por_dentro, sube, baja, funciona, polea, contrapeso, freno, puertas, despiece, de_cerca, gira, lejos | cabina, contrapeso, polea_asc, motor_asc, cables, guia, freno_seg, hueco |
| `aspiradora` | Aspiradora ciclonica en corte | general, por_dentro, funciona, ciclon, motor, filtro, deposito, despiece, de_cerca, gira, lejos | ciclon_a, deposito_a, filtro_a, ventilador_a, motor_a, tubo_a, polvo0 |
| `bascula` | Bascula de bano mecanica | general, por_dentro, funciona, pesa, palancas, muelle, disco, despiece, de_cerca, gira, lejos | tapa_b, palanca_b0, muelle_b, cremallera, pinon_b, disco_b, peso_b |
| `boligrafo` | Boli de clic en corte | general, por_dentro, clic, otro_clic, funciona, leva, muelle, punta, escribe, despiece, de_cerca, gira, lejos | cuerpo_boli, pulsador, leva, muelle_boli, recambio, tinta, punta_boli, clip |
| `bomba_agua` | Bomba centrifuga en corte | general, por_dentro, funciona, rodete, espiral, entrada, salida, despiece, de_cerca, gira, lejos | voluta, rodete, eje_b, motor_b, entrada_b, salida_b, deposito_b, agua00 |
| `brazo_robot` | Brazo robot industrial | general, por_dentro, funciona, coge, deja, reductora, pinza, despiece, de_cerca, gira, lejos | base_r, hombro_r, reductora_r, brazo_r, correa_r, antebrazo_r, pinza_r, caja_r |
| `cadena_bici` | Transmision de una bici | general, por_dentro, pedalea, marchas, cambio, plato, rueda_libre, funciona, despiece, de_cerca, gira, lejos | plato_b, biela, pedal, eslabon0, pinon0, pinon4, cambio_b, buje, trinquete0, cubierta |
| `cafetera` | Cafetera italiana (moka) en corte | general, por_dentro, funciona, calienta, sube, chimenea, valvula, despiece, de_cerca, gira, lejos | deposito, embudo, cafe_molido, jarra, chimenea, valvula, agua_dep, llama |
| `caja_cambios` | Caja de cambios manual en corte | general, por_dentro, punto_muerto, primera, segunda, tercera, funciona, horquilla, engranajes, despiece, de_cerca, gira, lejos | eje_entrada, eje_intermedio, eje_salida, salida0, salida1, salida2, collarin_a, horquilla_a, caja_cc |
| `camara_foto` | Camara reflex en corte | general, por_dentro, funciona, visor, espejo, obturador, diafragma, sensor, despiece, de_cerca, gira, lejos | objetivo, espejo_f, pentaprisma, cortinilla, sensor_f, diafragma0, visor_f |
| `candado` | Candado de llave en corte | general, por_dentro, funciona, llave, pernos, gira_llave, abre, cierra, despiece, de_cerca, gira, lejos | cuerpo_c, arco, cilindro_c, perno_llave0, perno_cont0, leva_c, cerrojo_i, llave_c |
| `cinturon` | Enrollador del cinturon de seguridad | general, por_dentro, funciona, tira, frenazo, recoge, trinquete, despiece, de_cerca, gira, lejos | carrete, cinta, muelle_espiral, rueda_bloqueo, trinquete_c, pendulo_c, caja_c |
| `cisterna` | Cisterna del vater en corte | general, por_dentro, funciona, descarga, llena, flotador, tapon, rebosadero, despiece, de_cerca, gira, lejos | tapon_goma, cadena, palanca, flotador, valvula_llen, rebosadero, agua_cis, tanque, taza |
| `deposito_agua` | Deposito elevado (torre de agua) con bomba, tuberia y casa | general, por_dentro, funciona, bombea, baja, presion, deposito, despiece, de_cerca, gira, lejos | deposito_d, agua_d, columna_d, bomba_d, tuberia_d, casa_d, grifo_d, manometro_d |
| `diferencial` | Diferencial de coche en corte | general, por_dentro, funciona, curva, atascada, pinon_corona, satelites, despiece, de_cerca, gira, lejos | pinon_dif, corona, satelite, planetario_izq, palier_izq, rueda_dif_izq, rueda_dif_der, caja_dif |
| `direccion` | Direccion de cremallera de un coche | general, por_dentro, funciona, izquierda, derecha, pinon, ruedas, despiece, de_cerca, gira, lejos | volante_dir, columna, pinon, cremallera_dir, bieleta_izq, rueda_izq, rueda_der, caja_dir |
| `disco_duro` | Disco duro por dentro | general, por_dentro, funciona, busca, cabezal, lee, aparca, despiece, de_cerca, arriba, gira, lejos | plato, brazo_hdd, cabezal_hdd, bobina_hdd, iman_hdd, eje_hdd, caja_hdd, pista |
| `dron` | Dron de cuatro helices | general, por_dentro, funciona, sube, avanza, rota, helices, despiece, de_cerca, gira, lejos | cuerpo_d, bateria_d, placa_d, variador0, motor_d0, helice_d0, camara_d |
| `embrague` | Embrague de coche en corte | general, por_dentro, funciona, pisar, soltar, friccion, despiece, de_cerca, gira, lejos | volante_motor, disco_emb, plato, diafragma, cojinete, eje_caja, campana |
| `escalera_mecanica` | Escalera mecanica en corte | general, por_dentro, sube, peldanos, vuelta, motor, pasamanos, funciona, despiece, de_cerca, gira, lejos | peldano0, rueda_arriba, rueda_abajo, motor_esc, pasamanos, armazon, persona |
| `esclusa` | Esclusa de un canal | general, por_dentro, funciona, entra, llena, sale, compuerta, despiece, de_cerca, gira, lejos | camara_e, compuerta_baja, compuerta_alta, agua_camara, conducto, barco, valvula_e |
| `excavadora` | Excavadora | general, por_dentro, levanta, cava, cilindro, funciona, gira_torreta, orugas, cazo, despiece, de_cerca, gira, lejos | pluma, balancin, cazo, cil1_cuerpo, cil1_vastago, cil1_aceite, cabina_ex, oruga_d, torreta, contrapeso_ex |
| `extintor` | Extintor de polvo en corte | general, por_dentro, funciona, pasador, aprieta, sale, manometro, despiece, de_cerca, gira, lejos | cuerpo_ex, polvo_ex, sifon, palanca_ex, pasador_ex, manometro_ex, manguera, vastago_ex |
| `freno_disco` | Freno de disco de coche en corte | general, por_dentro, funciona, frena, pastillas, piston, calor, despiece, de_cerca, gira, lejos | disco, pinza, pastilla_ext, pastilla_int, piston_freno, latiguillo, buje |
| `grapadora` | Grapadora en corte | general, por_dentro, grapa, funciona, cuchilla, yunque, muelle, despiece, de_cerca, gira, lejos | brazo_g, cargador, tira_grapas, muelle_g, cuchilla, yunque, grapa_sola, papel_g, base_g |
| `grifo` | Grifo de rosca en corte | general, por_dentro, abre, cierra, funciona, gotea, zapata, rosca, despiece, de_cerca, gira, lejos | maneta, husillo, zapata, asiento, cuerpo_grifo, cano, chorro |
| `grua` | Grua torre | general, por_dentro, sube, carro, gira_grua, funciona, contrapeso, tambor, gancho, despiece, de_cerca, gira, lejos | mastil_l0, pluma_l0, contrapeso, carro, gancho, tambor, caseta, cabina, corona, carga |
| `helicoptero` | Cabeza del rotor de un helicoptero | general, por_dentro, funciona, colectivo, ciclico, plato, cola, despiece, de_cerca, gira, lejos | pala0, plato_fijo, plato_movil, servo0, mastil, caja_engranajes, rotor_cola, fuselaje_h |
| `impresora_3d` | Impresora 3D de filamento | general, por_dentro, funciona, boquilla, capas, extrusor, bobina, despiece, de_cerca, gira, lejos | boquilla, cabezal_3d, cama, filamento, bobina_fil, extrusor, pieza, marco |
| `junta_dilatacion` | Junta de dilatacion de peine entre dos tramos de puente | general, por_dentro, funciona, calor, frio, dientes, apoyo, coche, despiece, de_cerca, gira, lejos | tramo_a, tramo_b, peine_a, peine_b, pila_j, rodillo_j, coche_j |
| `lavadora` | Lavadora de carga frontal en corte | general, por_dentro, lava, centrifuga, llena, desagua, motor, funciona, despiece, de_cerca, gira, lejos | tambor, cuba, pala, motor_lav, correa, polea, bomba, muelle_lav, agua_lav |
| `maquina_vapor` | Maquina de vapor en corte | general, por_dentro, funciona, caldera, piston, valvula, volante, despiece, de_cerca, gira, lejos | caldera, fuego_v, cilindro_v, piston_v, corredera, biela_v, volante, cruceta |
| `mechero` | Mechero de piedra en corte | general, por_dentro, funciona, ruedecilla, gas, llama, piedra, despiece, de_cerca, gira, lejos | cuerpo_m, butano, ruedecilla, piedra_m, muelle_m, pulsador, valvula_m, llama_m |
| `microondas` | Microondas en corte | general, por_dentro, funciona, magnetron, ondas, plato, moleculas, despiece, de_cerca, gira, lejos | magnetron, guia_ondas, cavidad, plato_mo, taza, molecula, transformador_mo |
| `molino_agua` | Molino de agua | general, por_dentro, funciona, rueda, engranajes, piedras, despiece, de_cerca, gira, lejos | rueda_agua, canal_m, rueda_foso, linterna, piedra_volandera, piedra_fija, tolva |
| `motor_coche` | Motor de coche de cuatro tiempos en corte | general, por_dentro, funciona, admision, compresion, explosion, escape, rapido, despiece, de_cerca, gira, lejos | piston, biela, ciguenal, valvula_adm, valvula_esc, bujia, mezcla, cilindro, culata, volante |
| `motor_cohete` | Motor cohete de combustible liquido | general, por_dentro, funciona, depositos, turbobomba, camara, tobera, empuje, despiece, de_cerca, gira, lejos | deposito_comb, deposito_oxi, turbobomba, inyector, camara_comb, tobera, llama_c |
| `motor_electrico` | Motor electrico de corriente continua en corte | general, por_dentro, funciona, iman, bobina, escobillas, al_reves, rapido, despiece, de_cerca, gira, lejos | iman_n, iman_s, bobinas, nucleo_rotor, colector, escobilla, eje_motor_e, carcasa_motor |
| `motor_wankel` | Motor rotativo Wankel | general, por_dentro, funciona, admision, compresion, explosion, escape, rotor, despiece, de_cerca, gira, lejos | carcasa_w, rotor_w, eje_excentrico, bujia0, pinon_fijo, corona_rotor, tapa_w |
| `nevera` | Nevera en corte | general, por_dentro, funciona, compresor, condensador, evaporador, puerta, despiece, de_cerca, gira, lejos | compresor_n, condensador, capilar, evaporador, puerta_n, balda, cuerpo_nevera |
| `olla_presion` | Olla a presion en corte | general, por_dentro, funciona, cierre, hierve, presion, valvula, despiece, de_cerca, gira, lejos | cuerpo_o, tapa_o, goma_o, valvula_o, indicador_o, agua_o, comida_o |
| `panel_solar` | Panel solar | general, por_dentro, funciona, celula, corriente, nube, despiece, de_cerca, gira, lejos | cristal_s, celulas, marco_s, caja_conexion, capa_n, capa_p, bombilla_s, sol |
| `paraguas` | Paraguas en corte | general, por_dentro, abre, cierra, funciona, pestillo, tirantes, lluvia, despiece, de_cerca, gira, lejos | tela, varilla0, tirante0, corredera, pestillo, baston, puno, corona_p |
| `piano_tecla` | Tecla de un piano de cola en corte | general, por_dentro, funciona, pulsa, martillo, apagador, cuerda, despiece, de_cerca, gira, lejos | tecla_p, balancin, martillo_p, cuerda_p, apagador, caja_p |
| `polipasto` | Polipasto | general, por_dentro, tira, tramos, fuerza, funciona, poleas, despiece, de_cerca, gira, lejos | bloque_arriba, bloque_abajo, polea_a0, tramo1, tramo_tiro, carga_p, viga_p, mango_p |
| `prensa_hidraulica` | Gato / prensa hidraulica en corte | general, por_dentro, empuja, pascal, bombea, funciona, valvula, baja, piston_grande, despiece, de_cerca, gira, lejos | piston_peq, piston_gra, aceite_peq, palanca, valvula1, tubo_union, deposito, coche_h |
| `presa` | Central hidroelectrica en una presa | general, por_dentro, funciona, tuberia, turbina, generador, compuerta, despiece, de_cerca, gira, lejos | muro_presa, embalse, tuberia_forzada, turbina_p, generador_p, compuerta_p, central, torre_p |
| `puente_colgante` | Puente colgante: torres, cables, pendolas y anclajes | general, por_dentro, funciona, cable, pendolas, torres, anclaje, despiece, de_cerca, gira, lejos | torre_c, cable_c, pendola_c, anclaje_c, tablero_c, camion_c |
| `puente_levadizo` | Puente levadizo basculante | general, por_dentro, funciona, sube, contrapeso, motor, barco, despiece, de_cerca, gira, lejos | tablero_i, contrapeso_i, eje_i, pila_i, sector_i, pinon_i, barco_p |
| `reactor_nuclear` | Central nuclear de agua a presion | general, por_dentro, funciona, nucleo, barras, vapor, turbina, despiece, de_cerca, gira, lejos | contencion, vasija, combustible0, barra_control0, gen_vapor, turbina_n, torre_n, bomba_n |
| `reloj_mecanico` | Reloj de pendulo en corte | general, por_dentro, funciona, escape, pendulo, engranajes, agujas, despiece, de_cerca, gira, lejos | pendulo, ancla, rueda_escape, rueda_intermedia, rueda_centro, barrilete, esfera_reloj, caja_reloj |
| `sacacorchos` | Sacacorchos de alas | general, por_dentro, funciona, enrosca, alas, saca, despiece, de_cerca, gira, lejos | cuerpo_s, eje_s, espiral, ala_i, manivela, corcho, botella |
| `secador` | Secador de pelo en corte | general, por_dentro, funciona, ventilador, resistencia, aire, despiece, de_cerca, gira, lejos | ventilador_s, motor_s, resistencia_s, boquilla, rejilla_s, mango |
| `submarino` | Submarino en corte | general, por_dentro, funciona, sumerge, emerge, tanques, timones, despiece, de_cerca, gira, lejos | casco, tanque_lastre0, agua_tanque0, botella_aire0, helice_sub, timon_p, vela_sub |
| `teclado` | Tecla mecanica de un teclado en corte | general, por_dentro, funciona, pulsa, contacto, senal, suelta, despiece, de_cerca, gira, lejos | tecla_k, vastago, muelle_k, lamina_fija, lamina_movil, placa_k, chip_k, pantalla_k |
| `tornillo_arquimedes` | Tornillo de Arquimedes | general, por_dentro, funciona, bolsas, sale_arriba, abajo, despiece, de_cerca, gira, lejos | rosca_a, eje_a, tubo_t, bolsa0, motor_t, canal_t |
| `tostadora` | Tostadora en corte | general, por_dentro, funciona, baja, calienta, salta, electroiman, despiece, de_cerca, gira, lejos | pan_a, resistencia_a, carro, palanca, muelle_t, electroiman, cuerpo_t |
| `transformador` | Transformador en corte | general, por_dentro, funciona, campo, primario, secundario, bombilla, chapas, despiece, de_cerca, gira, lejos | nucleo, primario, secundario, campo_mag, caja_trafo, bombilla_t |
| `tuneladora` | Tuneladora (TBM) en corte excavando y forrando el tunel | general, por_dentro, funciona, cabeza, tornillo, anillos, gatos, despiece, de_cerca, gira, lejos | terreno_t, cabeza_t, disco_t, escudo_t, tornillo_t, cinta_t, gato_t, anillo_t |
| `turbina_avion` | Motor a reaccion de avion (turbofan) en corte | general, por_dentro, funciona, ventilador, compresor, combustion, turbina, arranca, despiece, de_cerca, gira, lejos | ventilador, compresor, camara_comb, turbina, eje_motor, tobera, gondola, nucleo |
| `turbo` | Turbocompresor en corte | general, por_dentro, funciona, turbina, compresor, eje, soplado, despiece, de_cerca, gira, lejos | rueda_turbina, rueda_compresor, eje_turbo, caracol_cal, caracol_frio, cuerpo_central |

## Estilo "barrio" (canal de ingeniería, desde el 12/12)

`"blender": {"mecanismo": "esclusa", "estilo": "barrio", "cielo": "dia"}` (o `"atardecer"`). Lo hace `barrio.py` y no toca las maquetas:

- quita el fondo y las luces de estudio y pone cielo con degradado y sol;
- pone la maqueta encima de un trozo de terreno cortado como una tarta (la cara de delante enseña las capas) en **un sitio que
  tenga sentido para ella** (dueño 12/12: nada de una esclusa en un barrio). `SITIO_DE` en `barrio.py` da el de cada maqueta:
  `canal` (esclusa entre montes de selva), `rio`, `montana` (presa, tuneladora), `ciudad`, `obra` (grúa, excavadora), `campo`
  (aerogenerador, panel solar), `industrial`, `aeropuerto`, `mar` (submarino bajo el agua), `barrio` (depósito de agua),
  `casa` (cocina en corte para los electrodomésticos), `escritorio` y `taller` (el resto). `"sitio"` lo cambia a mano. Si una
  maqueta trae su propio suelo enorme, se quita y el césped del bloque va a esa altura (los cimientos quedan en la tierra);
- abre y sube un poco todos los planos (`encuadre`) para que se vean las capas y el cielo, y en cada cambio de frase la cámara
  se desliza 0,9 s desde el plano anterior en vez de cortar (`continua`);
- la pieza de cada `llamada` se pinta de naranja brillante mientras dura su frase (`resaltar`).

Subtítulos `"palabra"` en el centro (`"y_sub": 980`). Prueba: `cut900` (no está en la cola, no se publica).

## Probar en local

    blender -b -P motor/blender/pintar.py -- episodios/ysiNNN.json voz.json salida/     # HOJA=2,8,15 solo esos segundos
    python3 motor/blender/montar.py voz episodios/ysiNNN.json en voz/
    python3 motor/blender/montar.py video episodios/ysiNNN.json en voz/ salida/ final/

Sin `MOTOR3D=cycles` pinta con EEVEE (rápido con tarjeta gráfica, para revisar). En GitHub, a mano: `workflow_dispatch` de
"Shorts en Blender" con los ids, o una rama `claude/**` que toque `motor/blender/render.txt`.

## Archivos

- `comun.py`: materiales, piezas, luces de estudio del canal, cámara.
- `pintar.py`: lee el episodio y los tiempos de la voz y pinta los fotogramas (todos o un `TROZO=i/n`).
- `montar.py`: `voz` (narra y guarda tiempos) y `video` (fotogramas + rótulos + subtítulos + audio) con el `render.py` de siempre.
- `mecanismos/*.py`: una clase `Mecanismo` con `ACCIONES` y `fotograma(b3d, p, t, f)` que devuelve cámara, punto al que mira y lente.
- `validar.py`: comprueba los episodios sin Blender.
