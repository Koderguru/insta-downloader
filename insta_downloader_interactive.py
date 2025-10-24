#!/usr/bin/env python3
"""
Instagram Content Downloader - Interactive Version
Simple menu-based Instagram content downloader
"""

import os
import sys
from getpass import getpass

try:
    import instaloader
except ImportError:
    print("❌ Error: instaloader module not found.")
    print("Please install it using: pip3 install instaloader")
    sys.exit(1)


class InstaDownloader:
    """Instagram content downloader using Instaloader library."""
    
    def __init__(self):
        """Initialize the Instagram downloader."""
        self.loader = instaloader.Instaloader(
            download_videos=True,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False,
            post_metadata_txt_pattern='',
        )
        self.logged_in = False
    
    def login(self):
        """Login to Instagram for accessing stories and private content."""
        try:
            print("\n🔐 LOGIN TO INSTAGRAM")
            print("=" * 50)
            username = input("Enter your Instagram username: ").strip()
            if not username:
                print("⚠️  Skipping login. You can only access public content.")
                return False
            
            password = getpass("Enter your Instagram password: ")
            
            print("⏳ Logging in...")
            self.loader.login(username, password)
            self.logged_in = True
            print(f"✅ Successfully logged in as {username}")
            return True
            
        except instaloader.exceptions.BadCredentialsException:
            print("❌ Login failed: Invalid credentials")
            return False
        except instaloader.exceptions.TwoFactorAuthRequiredException:
            print("❌ Two-factor authentication required.")
            return False
        except Exception as e:
            print(f"❌ Login error: {e}")
            return False
    
    def download_profile_pic(self):
        """Download profile picture."""
        try:
            import requests
            
            print("\n📸 DOWNLOAD PROFILE PICTURE")
            print("=" * 50)
            username = input("Enter Instagram username: ").strip()
            
            if not username:
                print("❌ Username cannot be empty!")
                return
            
            print(f"⏳ Downloading profile picture of @{username}...")
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            os.makedirs(f"downloads/{username}", exist_ok=True)
            
            # Download profile picture
            profile_pic_url = profile.profile_pic_url
            response = requests.get(profile_pic_url)
            
            if response.status_code == 200:
                filename = f"downloads/{username}/{username}_profile_pic.jpg"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"✅ Profile picture downloaded successfully!")
                print(f"📁 Saved to: {filename}")
            else:
                print(f"❌ Failed to download (HTTP {response.status_code})")
            
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"❌ Profile @{username} does not exist!")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def download_post(self):
        """Download a single Instagram post."""
        try:
            print("\n📥 DOWNLOAD POST")
            print("=" * 50)
            print("You can enter:")
            print("  - Full URL: https://www.instagram.com/p/ABC123/")
            print("  - Or just shortcode: ABC123")
            
            post_url = input("\nEnter post URL or shortcode: ").strip()
            
            if not post_url:
                print("❌ URL/shortcode cannot be empty!")
                return
            
            # Extract shortcode from URL if full URL provided
            if 'instagram.com' in post_url:
                if '/p/' in post_url:
                    shortcode = post_url.split('/p/')[-1].split('/')[0].split('?')[0]
                elif '/reel/' in post_url:
                    shortcode = post_url.split('/reel/')[-1].split('/')[0].split('?')[0]
                else:
                    print("❌ Invalid Instagram post URL!")
                    return
            else:
                shortcode = post_url
            
            print(f"⏳ Downloading post: {shortcode}...")
            post = instaloader.Post.from_shortcode(self.loader.context, shortcode)
            
            self.loader.download_post(post, target=f"downloads/{post.owner_username}")
            
            print(f"✅ Post downloaded successfully!")
            print(f"📁 Saved to: downloads/{post.owner_username}/")
            
        except instaloader.exceptions.QueryReturnedNotFoundException:
            print("❌ Post not found! Check the URL/shortcode.")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def download_stories(self):
        """Download stories from a user."""
        if not self.logged_in:
            print("\n⚠️  Stories download requires login!")
            choice = input("Do you want to login now? (y/n): ").strip().lower()
            if choice == 'y':
                if not self.login():
                    return
            else:
                print("❌ Cannot download stories without login.")
                return
        
        try:
            print("\n📖 DOWNLOAD STORIES")
            print("=" * 50)
            username = input("Enter Instagram username: ").strip()
            
            if not username:
                print("❌ Username cannot be empty!")
                return
            
            print(f"⏳ Downloading stories from @{username}...")
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            story_count = 0
            for story in self.loader.get_stories(userids=[profile.userid]):
                for item in story.get_items():
                    self.loader.download_storyitem(item, target=f"downloads/{username}/stories")
                    story_count += 1
            
            if story_count > 0:
                print(f"✅ Downloaded {story_count} stories successfully!")
                print(f"📁 Saved to: downloads/{username}/stories/")
            else:
                print(f"ℹ️  No active stories found for @{username}")
                
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"❌ Profile @{username} does not exist!")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def download_multiple_posts(self):
        """Download multiple posts from a profile."""
        try:
            print("\n📥 DOWNLOAD POSTS FROM PROFILE")
            print("=" * 50)
            username = input("Enter Instagram username: ").strip()
            
            if not username:
                print("❌ Username cannot be empty!")
                return
            
            max_posts = input("How many posts to download? (Enter number or 'all'): ").strip()
            
            if max_posts.lower() == 'all':
                max_count = None
                print(f"⏳ Downloading all posts from @{username}...")
            else:
                try:
                    max_count = int(max_posts)
                    print(f"⏳ Downloading {max_count} posts from @{username}...")
                except ValueError:
                    print("❌ Invalid number! Using default: 5 posts")
                    max_count = 5
            
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            count = 0
            for post in profile.get_posts():
                if max_count and count >= max_count:
                    break
                self.loader.download_post(post, target=f"downloads/{username}")
                count += 1
                print(f"  ✓ Downloaded post {count}/{max_count if max_count else '...'}")
            
            print(f"\n✅ Successfully downloaded {count} posts!")
            print(f"📁 Saved to: downloads/{username}/")
            
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"❌ Profile @{username} does not exist!")
        except instaloader.exceptions.PrivateProfileNotFollowedException:
            print(f"❌ Profile @{username} is private. Please login and follow this account.")
        except Exception as e:
            print(f"❌ Error: {e}")


def print_banner():
    """Print welcome banner."""
    print("\n" + "=" * 50)
    print("   📸 INSTAGRAM CONTENT DOWNLOADER 📸")
    print("=" * 50)


def print_menu():
    """Print main menu."""
    print("\n" + "─" * 50)
    print("MAIN MENU:")
    print("─" * 50)
    print("1. 📸 Download Profile Picture (DP)")
    print("2. 📥 Download Single Post")
    print("3. 📖 Download Stories (requires login)")
    print("4. 📋 Download Multiple Posts from Profile")
    print("5. 🚪 Exit")
    print("─" * 50)


def main():
    """Main function with interactive menu."""
    
    # Create downloads directory
    os.makedirs('downloads', exist_ok=True)
    
    # Initialize downloader
    downloader = InstaDownloader()
    
    # Print banner
    print_banner()
    
    while True:
        print_menu()
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            downloader.download_profile_pic()
        
        elif choice == '2':
            downloader.download_post()
        
        elif choice == '3':
            downloader.download_stories()
        
        elif choice == '4':
            downloader.download_multiple_posts()
        
        elif choice == '5':
            print("\n👋 Thank you for using Instagram Downloader!")
            print("📁 All downloads saved in 'downloads' folder")
            print("Goodbye! 🎉\n")
            break
        
        else:
            print("\n❌ Invalid choice! Please enter 1, 2, 3, 4, or 5.")
        
        # Ask if user wants to continue
        if choice in ['1', '2', '3', '4']:
            input("\n⏎ Press Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Program interrupted by user.")
        print("Goodbye! 👋\n")
        sys.exit(0)

