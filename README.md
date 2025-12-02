# chunithm-song-list

Scripts for generating a spreadsheet of available Chunithm songs. I made this to make it easier for viewers to request songs when I stream Chunithm.

## Configuration

Update the values in [config.py](./config.py) for your setup. See the comments there for more info.

## Usage

1. Fork this repo (the spreadsheet uses the images from Github so you need your own version).
2. Install [uv](https://docs.astral.sh/uv/). Set up venv and install dependencies.
3. Make a copy of my [speadsheet](https://chunithm-list.yhsanave.me).
4. Follow the [gspread guide](https://docs.gspread.org/en/latest/oauth2.html) to set up the sheets and API access.
5. Update the values in [config.py](./config.py). See the comments there for more info.
6. Run the scripts in the following order:

| Script                                     | Description                                                                   |
| ------------------------------------------ | ----------------------------------------------------------------------------- |
| [data.py](./data.py)                       | Parses your Chunithm data and populates the database                          |
| [convert-jackets.py](./convert-jackets.py) | Copies the jacket images and converts them to 50x50 PNGs for the spreadsheet. |
| [update-sheet.py](./update-sheet.py)       | Writes the data to the spreadsheet                                            |

7. Push the changes (generated images) to your repo on Github so the images can be accessed by the spreadsheet.