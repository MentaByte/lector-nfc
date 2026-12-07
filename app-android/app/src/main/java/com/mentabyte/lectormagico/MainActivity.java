package com.mentabyte.lectormagico;

import android.Manifest;
import android.annotation.SuppressLint;
import android.app.Activity;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothGatt;
import android.bluetooth.BluetoothGattCallback;
import android.bluetooth.BluetoothGattCharacteristic;
import android.bluetooth.BluetoothGattDescriptor;
import android.bluetooth.BluetoothGattService;
import android.bluetooth.BluetoothManager;
import android.bluetooth.BluetoothProfile;
import android.bluetooth.le.BluetoothLeScanner;
import android.bluetooth.le.ScanCallback;
import android.bluetooth.le.ScanFilter;
import android.bluetooth.le.ScanResult;
import android.bluetooth.le.ScanSettings;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.graphics.Color;
import android.graphics.Typeface;
import android.media.AudioAttributes;
import android.media.MediaPlayer;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.ParcelUuid;
import android.provider.OpenableColumns;
import android.view.Gravity;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Date;
import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

/**
 * App de prueba del Lector Mágico.
 * - Se conecta por Bluetooth LE al lector "LectorM".
 * - Reproduce canciones elegidas del teléfono con su propio reproductor.
 * - Cada tag controla el reproductor: play, pausa o siguiente.
 * - Responde al lector: 1 = acción ejecutada (vibración corta), 2 = tag desconocido (dos cortas).
 */
@SuppressLint("MissingPermission")
public class MainActivity extends Activity {

    // ---- Protocolo del lector (ver docs/protocolo-ble.md) ----
    static final UUID SERVICE  = UUID.fromString("8f3e0001-6b2a-4c1d-9e5f-2a7b3c4d5e01");
    static final UUID TAG_CHAR = UUID.fromString("8f3e0002-6b2a-4c1d-9e5f-2a7b3c4d5e01");
    static final UUID CMD_CHAR = UUID.fromString("8f3e0003-6b2a-4c1d-9e5f-2a7b3c4d5e01");
    static final UUID CCCD     = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");

    static final byte CMD_OK = 1, CMD_UNKNOWN = 2, CMD_TEST = 3;

    // ---- Tags y sus acciones ----
    static final String PLAY = "PLAY", PAUSE = "PAUSA", NEXT = "SIGUIENTE", TOGGLE = "PLAY/PAUSA";
    static final Map<String, String> TAGS = new LinkedHashMap<>();
    static {
        TAGS.put("2BC68D5D", PLAY);
        TAGS.put("0BD8715D", PAUSE);
        TAGS.put("0BD8725D", NEXT);
        TAGS.put("802FC85C", TOGGLE);
        TAGS.put("BTN1", TOGGLE);      // botón del lector
    }

    static final int REQ_PERMS = 1;
    static final int REQ_PICK_SONGS = 2;
    static final String PREFS = "lector";
    static final String PREF_SONGS = "songs";
    static final long SCAN_TIMEOUT_MS = 15000;
    static final long RECONNECT_DELAY_MS = 1500;

    private final Handler ui = new Handler(Looper.getMainLooper());
    private BluetoothAdapter adapter;
    private BluetoothLeScanner scanner;
    private BluetoothGatt gatt;
    private BluetoothGattCharacteristic cmdChar;

    // Reproductor
    private final List<Uri> songs = new ArrayList<>();
    private final List<String> songNames = new ArrayList<>();
    private int current = 0;
    private MediaPlayer player;        // canción actual
    private boolean playerReady = false;
    private MediaPlayer nextPlayer;    // siguiente canción, precargada para que suene al instante
    private boolean nextReady = false;
    private int nextIndex = -1;
    private TextView nowPlayingView, songsView;

    private boolean scanning = false;
    private boolean wantConnection = false;
    private boolean ready = false;

    private TextView statusView, lastTagView, logView;
    private ScrollView logScroll;
    private Button connectBtn, testBtn;

    // =========================================================
    // Interfaz
    // =========================================================
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        BluetoothManager bm = (BluetoothManager) getSystemService(BLUETOOTH_SERVICE);
        adapter = bm != null ? bm.getAdapter() : null;

        int pad = dp(20);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(pad, pad, pad, pad);
        root.setBackgroundColor(Color.parseColor("#FAFAF7"));

        TextView title = text("Lector Mágico · prueba", 24, true);
        root.addView(title);

        statusView = text("Desconectado", 16, false);
        statusView.setPadding(0, dp(8), 0, dp(12));
        root.addView(statusView);

        LinearLayout buttons = new LinearLayout(this);
        buttons.setOrientation(LinearLayout.HORIZONTAL);
        connectBtn = new Button(this);
        connectBtn.setText("Conectar");
        connectBtn.setOnClickListener(v -> onConnectClicked());
        testBtn = new Button(this);
        testBtn.setText("Probar vibración");
        testBtn.setEnabled(false);
        testBtn.setOnClickListener(v -> {
            sendCmd(CMD_TEST);
            log("Prueba de vibración enviada");
        });
        buttons.addView(connectBtn, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1));
        buttons.addView(testBtn, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1));
        root.addView(buttons);

        lastTagView = text("—", 34, true);
        lastTagView.setGravity(Gravity.CENTER);
        lastTagView.setPadding(0, dp(20), 0, dp(4));
        root.addView(lastTagView);

        nowPlayingView = text("", 15, false);
        nowPlayingView.setGravity(Gravity.CENTER);
        nowPlayingView.setPadding(0, 0, 0, dp(16));
        root.addView(nowPlayingView);

        Button pickBtn = new Button(this);
        pickBtn.setText("Elegir canciones");
        pickBtn.setOnClickListener(v -> pickSongs());
        root.addView(pickBtn);

        songsView = text("", 13, false);
        songsView.setPadding(0, dp(4), 0, dp(8));
        root.addView(songsView);

        StringBuilder map = new StringBuilder("Tags:\n");
        for (Map.Entry<String, String> e : TAGS.entrySet()) {
            map.append("  ").append(e.getKey()).append("  →  ").append(e.getValue()).append('\n');
        }
        TextView mapView = text(map.toString().trim(), 13, false);
        mapView.setTypeface(Typeface.MONOSPACE);
        root.addView(mapView);

        TextView logTitle = text("Registro", 14, true);
        logTitle.setPadding(0, dp(16), 0, dp(4));
        root.addView(logTitle);

        logScroll = new ScrollView(this);
        logView = text("", 12, false);
        logView.setTypeface(Typeface.MONOSPACE);
        logScroll.addView(logView);
        root.addView(logScroll, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1));

        setContentView(root);

        if (adapter == null) {
            setStatus("Este teléfono no tiene Bluetooth LE");
            connectBtn.setEnabled(false);
        }

        loadSongs();
        refreshSongs();
        preloadCurrent();
    }

    private TextView text(String s, int sp, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(Color.parseColor("#1F1F1C"));
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        return t;
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }

    private void setStatus(String s) {
        ui.post(() -> statusView.setText(s));
    }

    private void log(String s) {
        String time = new SimpleDateFormat("HH:mm:ss", Locale.US).format(new Date());
        ui.post(() -> {
            logView.append(time + "  " + s + "\n");
            logScroll.post(() -> logScroll.fullScroll(ScrollView.FOCUS_DOWN));
        });
    }

    private void updateButtons() {
        ui.post(() -> {
            connectBtn.setText(wantConnection ? "Desconectar" : "Conectar");
            testBtn.setEnabled(ready);
        });
    }

    // =========================================================
    // Permisos
    // =========================================================
    private String[] neededPerms() {
        if (Build.VERSION.SDK_INT >= 31) {
            return new String[]{Manifest.permission.BLUETOOTH_SCAN, Manifest.permission.BLUETOOTH_CONNECT};
        }
        return new String[]{Manifest.permission.ACCESS_FINE_LOCATION};
    }

    private boolean hasPerms() {
        for (String p : neededPerms()) {
            if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) return false;
        }
        return true;
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_PERMS) {
            if (hasPerms()) startScan();
            else setStatus("Sin permisos de Bluetooth no puedo conectarme");
        }
    }

    // =========================================================
    // Conexión
    // =========================================================
    private void onConnectClicked() {
        if (wantConnection) {
            disconnect();
            return;
        }
        if (!hasPerms()) {
            requestPermissions(neededPerms(), REQ_PERMS);
            return;
        }
        startScan();
    }

    private final Runnable scanTimeout = () -> {
        if (scanning) {
            stopScan();
            setStatus("No encontré el lector. ¿Está encendido? Reintentando…");
            log("No apareció LectorM en 15 s");
            if (wantConnection) ui.postDelayed(this::startScan, RECONNECT_DELAY_MS);
        }
    };

    private void startScan() {
        if (adapter == null || !adapter.isEnabled()) {
            setStatus("Activa el Bluetooth del teléfono");
            return;
        }
        if (scanning || gatt != null) return;
        wantConnection = true;
        updateButtons();
        scanner = adapter.getBluetoothLeScanner();
        if (scanner == null) {
            setStatus("Bluetooth no disponible");
            return;
        }
        ScanFilter filter = new ScanFilter.Builder().setServiceUuid(new ParcelUuid(SERVICE)).build();
        ScanSettings settings = new ScanSettings.Builder()
                .setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build();
        scanner.startScan(Collections.singletonList(filter), settings, scanCallback);
        scanning = true;
        setStatus("Buscando LectorM…");
        ui.postDelayed(scanTimeout, SCAN_TIMEOUT_MS);
    }

    private void stopScan() {
        ui.removeCallbacks(scanTimeout);
        if (scanning && scanner != null) {
            try {
                scanner.stopScan(scanCallback);
            } catch (Exception ignored) {
            }
        }
        scanning = false;
    }

    private final ScanCallback scanCallback = new ScanCallback() {
        @Override
        public void onScanResult(int callbackType, ScanResult result) {
            if (!scanning) return;
            stopScan();
            BluetoothDevice device = result.getDevice();
            setStatus("Conectando…");
            log("Lector encontrado: " + device.getAddress());
            gatt = device.connectGatt(MainActivity.this, false, gattCallback, BluetoothDevice.TRANSPORT_LE);
        }

        @Override
        public void onScanFailed(int errorCode) {
            scanning = false;
            setStatus("Error al buscar (" + errorCode + ")");
            log("Fallo de escaneo: " + errorCode);
        }
    };

    private void disconnect() {
        wantConnection = false;
        ready = false;
        stopScan();
        ui.removeCallbacksAndMessages(null);
        if (gatt != null) {
            gatt.disconnect();
            gatt.close();
            gatt = null;
        }
        cmdChar = null;
        setStatus("Desconectado");
        updateButtons();
    }

    private final BluetoothGattCallback gattCallback = new BluetoothGattCallback() {
        @Override
        public void onConnectionStateChange(BluetoothGatt g, int status, int newState) {
            if (newState == BluetoothProfile.STATE_CONNECTED) {
                log("Conectado, buscando servicios…");
                ui.post(g::discoverServices);
            } else if (newState == BluetoothProfile.STATE_DISCONNECTED) {
                g.close();
                ui.post(() -> {
                    if (gatt == g) gatt = null;
                    cmdChar = null;
                    ready = false;
                    updateButtons();
                    if (wantConnection) {
                        setStatus("Se perdió la conexión. Reconectando…");
                        log("Desconectado (estado " + status + ")");
                        ui.postDelayed(MainActivity.this::startScan, RECONNECT_DELAY_MS);
                    }
                });
            }
        }

        @Override
        public void onServicesDiscovered(BluetoothGatt g, int status) {
            BluetoothGattService svc = g.getService(SERVICE);
            if (svc == null) {
                log("El dispositivo no tiene el servicio del lector");
                g.disconnect();
                return;
            }
            BluetoothGattCharacteristic tag = svc.getCharacteristic(TAG_CHAR);
            cmdChar = svc.getCharacteristic(CMD_CHAR);
            if (tag == null || cmdChar == null) {
                log("Faltan características en el lector");
                g.disconnect();
                return;
            }
            g.setCharacteristicNotification(tag, true);
            BluetoothGattDescriptor desc = tag.getDescriptor(CCCD);
            if (desc == null) {
                log("La característica TAG no permite notificaciones");
                return;
            }
            byte[] enable = BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE;
            if (Build.VERSION.SDK_INT >= 33) {
                g.writeDescriptor(desc, enable);
            } else {
                desc.setValue(enable);
                g.writeDescriptor(desc);
            }
        }

        @Override
        public void onDescriptorWrite(BluetoothGatt g, BluetoothGattDescriptor d, int status) {
            if (status == BluetoothGatt.GATT_SUCCESS) {
                ready = true;
                updateButtons();
                setStatus("Conectado ✓  Acerca un tag al lector");
                log("Listo para recibir tags");
            } else {
                log("No se pudieron activar las notificaciones (" + status + ")");
            }
        }

        // Android 13 o superior
        @Override
        public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic c, byte[] value) {
            if (TAG_CHAR.equals(c.getUuid())) onTag(value);
        }

        // Android 12 o anterior
        @Override
        @SuppressWarnings("deprecation")
        public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic c) {
            if (TAG_CHAR.equals(c.getUuid())) onTag(c.getValue());
        }
    };

    // =========================================================
    // Tags y acciones
    // =========================================================
    private void onTag(byte[] value) {
        if (value == null || value.length == 0) return;
        String uid = new String(value, StandardCharsets.UTF_8).trim().toUpperCase(Locale.US);
        ui.post(() -> handleTag(uid));
    }

    private void handleTag(String uid) {
        String action = TAGS.get(uid);
        if (action == null) {
            lastTagView.setText("¿?");
            log("Tag desconocido: " + uid);
            sendCmd(CMD_UNKNOWN);
            return;
        }
        if (songs.isEmpty()) {
            lastTagView.setText("Sin canciones");
            log(uid + " → " + action + ", pero no hay canciones elegidas");
            sendCmd(CMD_UNKNOWN);
            return;
        }
        boolean ok;
        switch (action) {
            case PLAY:
                ok = play();
                lastTagView.setText("▶  PLAY");
                break;
            case PAUSE:
                ok = pause();
                lastTagView.setText("❚❚  PAUSA");
                break;
            case NEXT:
                ok = next();
                lastTagView.setText("▶▶  SIGUIENTE");
                break;
            case TOGGLE:
                // Alterna según el estado actual: si suena, pausa; si no, reproduce
                if (player != null && player.isPlaying()) {
                    ok = pause();
                    lastTagView.setText("❚❚  PAUSA");
                    action = TOGGLE + " → pausa";
                } else {
                    ok = play();
                    lastTagView.setText("▶  PLAY");
                    action = TOGGLE + " → play";
                }
                break;
            default:
                ok = false;
        }
        log(uid + " → " + action + (ok ? "" : " (falló)"));
        sendCmd(ok ? CMD_OK : CMD_UNKNOWN);
    }

    // =========================================================
    // Reproductor interno
    // =========================================================
    private void pickSongs() {
        Intent i = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("audio/*");
        i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
        startActivityForResult(i, REQ_PICK_SONGS);
    }

    @Override
    @SuppressWarnings("deprecation")
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != REQ_PICK_SONGS || resultCode != RESULT_OK || data == null) return;

        List<Uri> picked = new ArrayList<>();
        if (data.getClipData() != null) {
            for (int k = 0; k < data.getClipData().getItemCount(); k++) {
                picked.add(data.getClipData().getItemAt(k).getUri());
            }
        } else if (data.getData() != null) {
            picked.add(data.getData());
        }
        if (picked.isEmpty()) return;

        stopPlayer();
        releaseNext();
        songs.clear();
        songNames.clear();
        for (Uri u : picked) {
            try {
                getContentResolver().takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION);
            } catch (SecurityException ignored) {
            }
            songs.add(u);
            songNames.add(displayName(u));
        }
        current = 0;
        saveSongs();
        refreshSongs();
        preloadCurrent();
        log(songs.size() + " canción(es) cargada(s)");
    }

    private String displayName(Uri u) {
        try (Cursor c = getContentResolver().query(u, new String[]{OpenableColumns.DISPLAY_NAME}, null, null, null)) {
            if (c != null && c.moveToFirst()) {
                String n = c.getString(0);
                if (n != null) return n.replaceFirst("\\.[^.]+$", "");
            }
        } catch (Exception ignored) {
        }
        return u.getLastPathSegment();
    }

    private void saveSongs() {
        StringBuilder sb = new StringBuilder();
        for (Uri u : songs) sb.append(u.toString()).append('\n');
        getSharedPreferences(PREFS, MODE_PRIVATE).edit().putString(PREF_SONGS, sb.toString()).apply();
    }

    private void loadSongs() {
        SharedPreferences p = getSharedPreferences(PREFS, MODE_PRIVATE);
        String saved = p.getString(PREF_SONGS, "");
        songs.clear();
        songNames.clear();
        for (String line : saved.split("\n")) {
            if (line.trim().isEmpty()) continue;
            Uri u = Uri.parse(line.trim());
            songs.add(u);
            songNames.add(displayName(u));
        }
    }

    private void refreshSongs() {
        ui.post(() -> {
            if (songs.isEmpty()) {
                songsView.setText("No hay canciones. Toca \"Elegir canciones\".");
                nowPlayingView.setText("");
                return;
            }
            StringBuilder sb = new StringBuilder();
            for (int k = 0; k < songNames.size(); k++) {
                sb.append(k == current ? "▶ " : "   ").append(k + 1).append(". ").append(songNames.get(k)).append('\n');
            }
            songsView.setText(sb.toString().trim());
            String state = player != null && player.isPlaying() ? "Sonando: " : "Lista: ";
            nowPlayingView.setText(state + songNames.get(current));
        });
    }

    private int wrap(int index) {
        return ((index % songs.size()) + songs.size()) % songs.size();
    }

    private MediaPlayer newPlayer(int index) throws Exception {
        MediaPlayer mp = new MediaPlayer();
        mp.setAudioAttributes(new AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_MUSIC)
                .build());
        mp.setDataSource(this, songs.get(index));
        return mp;
    }

    private void onSongFinished(MediaPlayer m) {
        if (m != player) return;
        log("Terminó: " + songNames.get(current));
        next();
    }

    /** Prepara en segundo plano la canción actual (sin reproducir) y luego la siguiente. */
    private void preloadCurrent() {
        stopPlayer();
        releaseNext();
        if (songs.isEmpty()) return;
        current = wrap(current);
        try {
            MediaPlayer mp = newPlayer(current);
            player = mp;
            playerReady = false;
            mp.setOnPreparedListener(m -> {
                if (m != player) return;
                playerReady = true;
                preloadNext();
            });
            mp.setOnCompletionListener(this::onSongFinished);
            mp.prepareAsync();
        } catch (Exception e) {
            player = null;
            log("No pude abrir " + songNames.get(current) + ": " + e.getMessage());
        }
    }

    /** Prepara en segundo plano la canción que sigue a la actual. */
    private void preloadNext() {
        releaseNext();
        if (songs.isEmpty()) return;
        int idx = wrap(current + 1);
        try {
            MediaPlayer mp = newPlayer(idx);
            nextPlayer = mp;
            nextIndex = idx;
            nextReady = false;
            mp.setOnPreparedListener(m -> {
                if (m == nextPlayer) nextReady = true;
            });
            mp.prepareAsync();
        } catch (Exception e) {
            nextPlayer = null;
        }
    }

    /** Respaldo: abre una canción de inmediato si no estaba precargada. */
    private boolean loadNow(int index) {
        stopPlayer();
        current = wrap(index);
        try {
            MediaPlayer mp = newPlayer(current);
            mp.prepare();
            mp.setOnCompletionListener(this::onSongFinished);
            player = mp;
            playerReady = true;
            preloadNext();
            return true;
        } catch (Exception e) {
            log("No pude abrir " + songNames.get(current) + ": " + e.getMessage());
            return false;
        }
    }

    private boolean play() {
        if ((player == null || !playerReady) && !loadNow(current)) return false;
        if (!player.isPlaying()) player.start();
        refreshSongs();
        return true;
    }

    private boolean pause() {
        if (player != null && playerReady && player.isPlaying()) player.pause();
        refreshSongs();
        return true;
    }

    private boolean next() {
        int idx = wrap(current + 1);
        if (nextPlayer != null && nextReady && nextIndex == idx) {
            // Cambio instantáneo a la canción ya precargada
            stopPlayer();
            player = nextPlayer;
            playerReady = true;
            nextPlayer = null;
            nextReady = false;
            current = idx;
            player.setOnCompletionListener(this::onSongFinished);
            player.start();
            preloadNext();
        } else {
            if (!loadNow(idx)) return false;
            player.start();
        }
        refreshSongs();
        return true;
    }

    private void stopPlayer() {
        if (player != null) {
            try {
                player.stop();
            } catch (Exception ignored) {
            }
            player.release();
            player = null;
        }
        playerReady = false;
    }

    private void releaseNext() {
        if (nextPlayer != null) {
            nextPlayer.release();
            nextPlayer = null;
        }
        nextReady = false;
        nextIndex = -1;
    }

    @SuppressWarnings("deprecation")
    private void sendCmd(byte cmd) {
        if (gatt == null || cmdChar == null) return;
        byte[] value = new byte[]{cmd};
        if (Build.VERSION.SDK_INT >= 33) {
            gatt.writeCharacteristic(cmdChar, value, BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT);
        } else {
            cmdChar.setValue(value);
            cmdChar.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT);
            gatt.writeCharacteristic(cmdChar);
        }
    }

    @Override
    protected void onDestroy() {
        disconnect();
        stopPlayer();
        releaseNext();
        super.onDestroy();
    }
}
