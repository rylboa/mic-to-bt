# main.py - Mic HP -> Speaker Bluetooth
# Pakai Kivy + PyJNIUS (AudioRecord + AudioTrack Android)

import threading
import time
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.clock import Clock
from kivy.utils import platform

# Hanya di Android pakai jnius, di PC cuma dummy biar gak error pas tes
is_android = platform == 'android'
if is_android:
    from jnius import autoclass, cast
    AudioRecord = autoclass('android.media.AudioRecord')
    AudioTrack = autoclass('android.media.AudioTrack')
    AudioManager = autoclass('android.media.AudioManager')
    MediaRecorder = autoclass('android.media.MediaRecorder')
    AudioFormat = autoclass('android.media.AudioFormat')
    AudioAttributes = autoclass('android.media.AudioAttributes')
    AudioManagerClass = autoclass('android.content.Context')
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Context = autoclass('android.content.Context')

class MicStreamer:
    def __init__(self):
        self.running = False
        self.thread = None
        self.gain = 1.5
        self.sample_rate = 16000
        self.channel_in = 16  # CHANNEL_IN_MONO = 16
        self.channel_out = 4  # CHANNEL_OUT_MONO = 4
        self.encoding = 2  # ENCODING_PCM_16BIT = 2

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=1)
            self.thread = None

    def _loop(self):
        if not is_android:
            print("Bukan Android, loop dummy")
            return

        # 1. Set mode komunikasi biar audio keluar ke BT
        activity = PythonActivity.mActivity
        audio_manager = cast('android.media.AudioManager', activity.getSystemService(Context.AUDIO_SERVICE))
        # MODE_IN_COMMUNICATION bikin latency lebih kecil
        audio_manager.setMode(AudioManager.MODE_IN_COMMUNICATION)
        audio_manager.setSpeakerphoneOn(False)
        # Paksa ke Bluetooth A2DP kalau ada
        try:
            audio_manager.setBluetoothA2dpOn(True)
        except Exception as e:
            print(f"A2DP: {e}")

        # 2. Buffer size
        min_in = AudioRecord.getMinBufferSize(self.sample_rate, self.channel_in, self.encoding)
        min_out = AudioTrack.getMinBufferSize(self.sample_rate, self.channel_out, self.encoding)
        buf_size = max(min_in, min_out) * 2

        recorder = AudioRecord(
            MediaRecorder.AudioSource.MIC,
            self.sample_rate,
            self.channel_in,
            self.encoding,
            buf_size
        )

        # AudioTrack pakai MODE_STREAM, output ke BT otomatis
        track = AudioTrack(
            AudioManager.STREAM_MUSIC,
            self.sample_rate,
            self.channel_out,
            self.encoding,
            buf_size,
            AudioTrack.MODE_STREAM
        )

        recorder.startRecording()
        track.play()

        print("Streaming jalan...")
        # Buffer short
        import array
        buf = array.array('h', [0] * (buf_size // 2))

        while self.running:
            # Baca dari Mic
            read = recorder.read(buf, 0, len(buf))
            if read > 0:
                # Naikin volume / gain
                if self.gain != 1.0:
                    for i in range(read):
                        v = int(buf[i] * self.gain)
                        if v > 32767:
                            v = 32767
                        elif v < -32768:
                            v = -32768
                        buf[i] = v
                # Tulis ke Speaker BT
                track.write(buf, 0, read)

        # Bersih-bersih
        try:
            recorder.stop()
            recorder.release()
            track.stop()
            track.release()
        except Exception as e:
            print(e)
        print("Streaming berhenti")

class MainLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', padding=20, spacing=15, **kwargs)
        self.streamer = MicStreamer()

        self.add_widget(Label(text='🎤 MIC HP -> SPEAKER BLUETOOTH', font_size=22, bold=True, size_hint_y=0.2))
        self.status = Label(text='Status: BERHENTI\n\n1. Pair Speaker BT dulu di Setting HP\n2. Klik MULAI\n3. Ngomong, suara keluar di Speaker', font_size=16, halign='center')
        self.add_widget(self.status)

        self.btn = Button(text='▶️ MULAI STREAM', font_size=20, background_color=(0.1, 0.7, 0.4, 1), size_hint_y=0.3)
        self.btn.bind(on_press=self.toggle)
        self.add_widget(self.btn)

        self.add_widget(Label(text='Volume / Gain Mic:', font_size=16, size_hint_y=0.1))
        self.slider = Slider(min=0.5, max=3.0, value=1.5, step=0.1)
        self.slider.bind(value=self.on_gain)
        self.add_widget(self.slider)
        self.gain_label = Label(text='Gain: 1.5x', font_size=14)
        self.add_widget(self.gain_label)

        self.add_widget(Label(text='Tips: Kalau delay, deketin HP ke Speaker.\nKalau feedback / nging, jauhin Mic dari Speaker & kecilin Gain.', font_size=13, color=(0.7, 0.7, 0.7, 1)))

    def on_gain(self, instance, value):
        self.streamer.gain = value
        self.gain_label.text = f'Gain: {value:.1f}x'

    def toggle(self, instance):
        if not self.streamer.running:
            self.streamer.start()
            self.btn.text = '⏹️ BERHENTI'
            self.btn.background_color = (0.8, 0.2, 0.2, 1)
            self.status.text = 'Status: 🔴 LIVE\nNgomong bro, suara masuk ke Speaker BT...'
        else:
            self.streamer.stop()
            self.btn.text = '▶️ MULAI STREAM'
            self.btn.background_color = (0.1, 0.7, 0.4, 1)
            self.status.text = 'Status: BERHENTI'

class MicToBTApp(App):
    def build(self):
        return MainLayout()

    def on_stop(self):
        # Pastiin stream berhenti pas app ditutup
        try:
            self.root.streamer.stop()
        except:
            pass

if __name__ == '__main__':
    MicToBTApp().run()
