# ha-antennes-france

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-antennes-france/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-antennes-france/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-antennes-france/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-antennes-france/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-antennes-france/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-antennes-france/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-antennes-france)](https://github.com/juju35/ha-antennes-france/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-antennes-france/blob/main/LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-antennes-france/main/custom_components/antennes_france/brand/icon.png" alt="Mobile Antennas France" width="120"></p>

<p align="center">💛 <b>Free and open source.</b> Support my work with a coffee or a <a href="https://github.com/juju35/ha-antennes-france">star on GitHub ⭐</a><br>
<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="36"></a></p>

Mobile antennas around a point in France, from the open data of the ANFR: sites, 5G sites, operators and the nearest one.

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-antennes-france&category=integration)

## Features

- **Sites, not systems**: a mast with four operators and three generations counts once
- **In service or technically operational** antennas only, not the planned ones
- **Several areas**: one device per area
- Update every 24 hours
- 22 languages, diagnostics without personal data

## Prerequisites

- Home Assistant 2025.8.0 or newer
- Outbound access to `data.anfr.fr` (Agence nationale des fréquences)
- A point in France

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-antennes-france&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Go to **Settings → Marketplace → Add from link**
2. Paste `https://github.com/juju35/ha-antennes-france`
3. Select **Integration** and click **Add**
4. Click **Install** and restart Home Assistant

### Manual

1. Download `antennes_france.zip` from the [latest release](https://github.com/juju35/ha-antennes-france/releases/latest)
2. Extract it into `/config/custom_components/antennes_france/`
3. Restart Home Assistant
<!-- ha-marketplace:exclude-end -->

## Configuration

Go to **Settings → Devices & services → Add integration** and search for **Mobile Antennas France**.

Give the area a name, place the point on the map and set the radius (up to 10 km, 1.5 km by default). The point starts on the home set in Home Assistant. Add the integration again to watch another area.

### Sensors

| Sensor | Description |
|---|---|
| Antenna sites | Number of sites in the area |
| 5G antenna sites | Those with at least one 5G system |
| Operators | Number of operators in the area |
| Nearest antenna | Distance |

## How it works

The ANFR publishes one line per system (operator, generation, band). The lines are read page by page, then gathered by site.

Your point and your radius are sent to the ANFR; the diagnostics hold neither.

To debug:

```yaml
logger:
  default: warning
  logs:
    custom_components.antennes_france: debug
```

## Development

```bash
pip install -r requirements_test.txt
uvx ruff check .
uvx ruff format --check .
pytest
```

The CI runs the tests on the latest Home Assistant and on 2025.8.0, the oldest supported.

### Releasing

1. Bump `version` in `custom_components/antennes_france/manifest.json` and `VERSION` in `custom_components/antennes_france/const.py`
2. Add a `## <version> - <date>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-antennes-france/blob/main/CHANGELOG.md)
3. Merge to `main`, then run the **Release** workflow by hand (`gh workflow run release.yml`)

## Translations

The integration follows the language of Home Assistant. Currently supported:

| Language | Code |
|---|---|
| Français | `fr` |
| English | `en` |
| Deutsch | `de` |
| Español | `es` |
| Српски (Serbian, Cyrillic) | `sr` |
| Srpski (Serbian, Latin) | `sr-Latn` |
| Italiano | `it` |
| Nederlands | `nl` |
| Português (Portugal) | `pt` |
| Polski | `pl` |
| Română | `ro` |
| Dansk | `da` |
| Svenska | `sv` |
| Български | `bg` |
| Русский | `ru` |
| Українська | `uk` |
| Magyar | `hu` |
| Slovenčina | `sk` |
| Čeština | `cs` |
| Slovenščina | `sl` |
| Latviešu | `lv` |
| Ελληνικά | `el` |

Contributions for additional languages are welcome!

## License

[MIT](https://github.com/juju35/ha-antennes-france/blob/main/LICENSE)

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>
