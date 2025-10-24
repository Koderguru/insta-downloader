# Instagram Downloader 📸

A simple and powerful Python tool to download Instagram content including posts, stories, reels, profile pictures, and highlights.

## Features ✨

- 📥 Download single posts (images and videos)
- 👤 Download all posts from any profile
- 🖼️ Download profile pictures in high quality
- 📖 Download Instagram stories (requires login)
- ⭐ Download Instagram highlights
- 🎬 Support for Reels and IGTV videos
- 🔐 Optional login for accessing private content
- 📊 Progress tracking during downloads
- 🎯 Limit number of posts to download

## Installation 🚀

1. **Clone this repository**
   ```bash
   git clone https://github.com/yourusername/instagram-downloader.git
   cd instagram-downloader
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage 💻

### Command Line Interface

#### Download a Single Post
```bash
python insta_downloader.py --post https://www.instagram.com/p/ABC123/
```

#### Download All Posts from a Profile
```bash
python insta_downloader.py --profile username
```

#### Download Profile Picture
```bash
python insta_downloader.py --profile-pic username
```

#### Download Stories (Requires Login)
```bash
python insta_downloader.py --stories username --login
```

### Interactive Mode

For a user-friendly menu interface:
```bash
python insta_downloader_interactive.py
```

## Command Line Options 🛠️

| Option | Description |
|--------|-------------|
| `--post` | Download a single post (URL or shortcode) |
| `--profile` | Download all posts from a profile |
| `--profile-pic` | Download profile picture |
| `--stories` | Download stories from a user (requires login) |
| `--highlights` | Download highlights from a profile |
| `--max-posts` | Limit the number of posts to download |
| `--login` | Enable interactive login prompt |

## Examples 📝

```bash
# Download recent posts from a profile
python insta_downloader.py --profile natgeo --max-posts 5

# Download everything from a profile
python insta_downloader.py --profile username --profile-pic username --highlights username

# Download a reel
python insta_downloader.py --post https://www.instagram.com/reel/XYZ789/
```

## Important Notes ⚠️

- **Rate Limiting**: Instagram has rate limits. Wait between downloads.
- **Login Required**: Stories and private profiles require login.
- **Legal Use**: Only download content you have permission to download.
- **Security**: Never share your Instagram credentials.

## Troubleshooting 🔧

- **"Login required"**: Use the `--login` flag
- **"Profile is private"**: Login and follow the account first
- **Rate limit errors**: Wait 10-15 minutes before trying again
- **Module not found**: Run `pip install -r requirements.txt`

## License 📄

This project is for educational purposes. Use responsibly and follow Instagram's Terms of Service.

## Contributing 🤝

Feel free to fork, modify, and improve this tool!

---

**Happy Downloading! 🎉**

