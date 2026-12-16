# Model-72 for Maschine+

**A three-oscillator Minimoog Model D emulation for standalone Maschine+.** CreativeCave ported [sd88me’s Model-72 for MPC and Force](https://github.com/sd88me/mpc-vst-model72) to Linux VST3 and rebuilt the panel around the two Maschine+ displays and eight touch-sensitive encoders.

The sound comes from [CA-72 by Idle Foundry](https://github.com/idlefoundry/ca-72). It models an early Model D with the CA3046 oscillator board. Idle Foundry used circuit simulations and measurements from a hardware instrument to develop the real-time models. The MPC version brought those models together in a hybrid engine, which this port retains.

On Maschine+, the MAIN page puts the preset selector, voice mode and filter controls within reach while you play the pads. Seven more pages follow the signal from oscillators and mixer through the filter and envelopes to feedback and stereo placement. The coloured switches and knob pointers follow the encoder values.

CreativeCave v0.1.1 · NativeOS 2.4 · Maschine 3.7.3 · Linux x86-64 VST3

[All instruments](https://github.com/photogeen/creativecave-plugins) · [Download with source](https://github.com/photogeen/maschine-vst-model-72/archive/refs/heads/main.zip) · [Licence](LICENSE)

## Screens

![Model-72 on both Maschine+ displays](screens/preview-1.png)

<details>
<summary>Explore the other panel views</summary>

**OSC**

![Model-72 OSC](screens/preview-2.png)

**FILTER**

![Model-72 FILTER](screens/preview-4.png)

**ENV**

![Model-72 ENV](screens/preview-5.png)

**CTRL**

![Model-72 CTRL](screens/preview-6.png)

**PATCH**

![Model-72 PATCH](screens/preview-7.png)

**STEREO**

![Model-72 STEREO](screens/preview-8.png)

**Plug-in browser**

![Model-72 browser](screens/overview.png)

</details>

Rendered from the Maschine+ panel artwork. The host adds the top button row and live value text.

## From a mono bass to a wide unison lead

Load **Felt Bass** from the 19 factory sounds. Hold a low pad, close the filter with encoder 5 and bring up Emphasis with encoder 6. Open MIXER and toggle oscillator 2 before turning its level up. This makes it easy to hear how much of the movement comes from the two oscillators beating against each other.

Back on MAIN, choose **LO**, switch to **UNISON** and raise Voices. On STEREO, add a little Detune and widen the placement. **Entropy** varies component characteristics between voices. For a rougher bass, lower the output level, open PATCH, enable Ext In and the output-to-input patch, then bring up Ext Vol slowly. This is an internal feedback loop. The plug-in has no external audio input.

![Model-72 mixer with separate oscillator and noise switches](screens/preview-3.png)

## How the two quality modes work

| Quality | Voice allocation | Filter and CPU use |
| --- | --- | --- |
| **LO** | Mono, poly or unison, up to ten voices | Uses the lighter model. Start here for chords and stacked voices. |
| **HI** | One voice | Combines the lighter voice model with the circuit filter. Try it on exposed bass and lead lines. |

The circuit filter builds its lookup tables in the background when the instrument loads. If you select HI immediately, the lighter filter plays until the tables are ready. To compare the filters, set LO to mono first and play the same phrase in both modes.

## Panel guide

| Page | What to try |
| --- | --- |
| MAIN | Select a preset, playing mode, voice count and quality. Loading a preset replaces the current sound. |
| OSC | Set range and waveform for all three oscillators. Detune oscillators 2 and 3. |
| MIXER | Switch sources on and balance their levels. |
| FILTER | Adjust tracking, contour, bass compensation and envelope timing. |
| ENV | Shape glide, sustain, decay and the loudness contour. |
| CTRL | Tune the instrument and set pitch bend, retrigger and modulation. |
| PATCH | Set feedback, priority, noise type, reference tone and gain. |
| STEREO | Spread and detune voices, change placement and vary component character. |

Buttons 2–8 select the seven secondary pages. Press the lit button again to return to MAIN. The VST3 state holds 62 parameters. Automation uses the last value in each audio block.

## Install

Tested target **NativeOS 2.4.0 · Maschine 3.7.3 · standalone Maschine+**. Save your project and back up your SD card first.

1. Download this repository and the [CreativeCave installer](https://github.com/photogeen/creativecave-plugins/archive/refs/heads/main.zip). Unzip side by side and remove the `-main` suffix from both folder names.
2. On Maschine+, open **Settings → System → Advanced → Custom Resources → EXPORT**. Use the resulting Built-in folder on your computer. Run the following in the parent directory with Python 3.10 or later.

```sh
python3 creativecave-plugins/install.py "/path/to/Built-in/3.7.3" SD-ready maschine-vst-model-72
```

3. Merge the contents of `SD-ready` into the SD card root. Preserve existing files. If you have other overlays or CreativeCave instruments, follow the [combined installation guide](https://github.com/photogeen/creativecave-plugins#installation) before copying.
4. Enable **Custom VSTs → RESCAN** and **Custom Resources → RELOAD**. In the first Sound slot select **Instrument → VST3 → CreativeCave → Model-72**. Press button 4 for **PANEL** and button 1 for **BACK**. Turn the encoder below a control to change it.

## Build from source

The Linux bundle in [SD/Native Instruments/VST](SD/Native%20Instruments/VST) ships with its source. Use Rust 1.100.1, the `x86_64-unknown-linux-gnu` target, Zig 0.14.1 and Python 3. The Rust dependencies are vendored. From this directory run

```sh
rustup target add x86_64-unknown-linux-gnu
chmod +x zigcc
sh build.sh
```

The build writes the bundle under `SD`. The installer verifies the original bundle and panel PNGs against `SHA256SUMS`. For a modified build, review the changes and update the corresponding hashes before packaging. The test host in [examples](examples) loads the Linux module directly. The shared [panel code](https://github.com/photogeen/creativecave-plugins/tree/main/panel) uses your local NI export.

## Licence and credits

**[GPL-3.0-or-later](LICENSE)**. CreativeCave adapted the VST3 wrapper, parameter layout, state handling and panel for Maschine+ on 17 December 2026.

Thank you to **[sd88me](https://github.com/sd88me/mpc-vst-model72/tree/1f7ce9ef97148f8309551b759c29a96c9fd1acea)** for the original port and for publishing the sources. Thank you to [Idle Foundry](https://github.com/idlefoundry/ca-72) for CA-72, its factory sounds and panel parts, and to the [plugin-kit](https://github.com/idlefoundry/plugin-kit) contributors for stereo placement. See the [engine history](upstream/engine/VENDORED.md) and [original notices](upstream/THIRD-PARTY-NOTICES.txt). The CreativeCave port adds numeric parameter access in ca72-mpc. The adapted [Worn artwork](https://github.com/idlefoundry/ca-72/tree/04f58b08d8c4029564e02a8b245419433e22a618/crates/ca72-panel/assets/worn) comes from a later revision with [Apache terms](artwork/source/LICENSE) and [notices](artwork/source/THIRD-PARTY-NOTICES.txt).

The VST3 wrapper builds on [vst3-rs](https://github.com/coupler-rs/vst3-rs) and its gain example. See [VST3-RS-LICENSE](VST3-RS-LICENSE), [vendored licences](vendor), [runtime notices](licenses) and the [NI Lab panel licence](https://github.com/photogeen/creativecave-plugins/blob/main/panel/LICENSE.txt). The browser instrument illustration is AI-generated. Product names belong to their respective owners. This independent community port has no manufacturer affiliation.
