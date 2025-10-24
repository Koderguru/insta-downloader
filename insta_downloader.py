#!/usr/bin/env python3
"""
Instagram Content Downloader
A simple tool to download Instagram posts, stories, reels, and profile pictures.
"""

import os
import sys
import argparse
from getpass import getpass

try:
    import instaloader
except ImportError:
    print("Error: instaloader module not found.")
    print("Please install it using: pip install instaloader")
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
    
    def login(self, username=None, password=None):
        """
        Login to Instagram (optional but allows access to private content).
        
        Args:
            username (str): Instagram username
            password (str): Instagram password
        """
        try:
            if username and password:
                self.loader.login(username, password)
            else:
                username = input("Enter your Instagram username (or press Enter to skip): ").strip()
                if username:
                    password = getpass("Enter your Instagram password: ")
                    self.loader.login(username, password)
                else:
                    print("Continuing without login (limited access to public content only)")
                    return
            
            self.logged_in = True
            print(f"✓ Successfully logged in as {username}")
        except instaloader.exceptions.BadCredentialsException:
            print("✗ Login failed: Invalid credentials")
        except instaloader.exceptions.TwoFactorAuthRequiredException:
            print("✗ Two-factor authentication required. Please use session file method.")
        except Exception as e:
            print(f"✗ Login error: {e}")
    
    def download_post(self, post_url_or_shortcode):
        """
        Download a single Instagram post.
        
        Args:
            post_url_or_shortcode (str): Instagram post URL or shortcode
        """
        try:
            # Extract shortcode from URL if full URL provided
            if 'instagram.com' in post_url_or_shortcode:
                shortcode = post_url_or_shortcode.split('/p/')[-1].split('/')[0]
                if not shortcode:
                    shortcode = post_url_or_shortcode.split('/reel/')[-1].split('/')[0]
            else:
                shortcode = post_url_or_shortcode
            
            print(f"Downloading post: {shortcode}")
            post = instaloader.Post.from_shortcode(self.loader.context, shortcode)
            self.loader.download_post(post, target=f"downloads/{post.owner_username}")
            print(f"✓ Successfully downloaded post to downloads/{post.owner_username}/")
            
        except instaloader.exceptions.PostChangedException:
            print("✗ Post has changed or been deleted")
        except Exception as e:
            print(f"✗ Error downloading post: {e}")
    
    def download_profile(self, username, max_posts=None):
        """
        Download all posts from a profile.
        
        Args:
            username (str): Instagram username
            max_posts (int): Maximum number of posts to download (None for all)
        """
        try:
            print(f"Downloading posts from @{username}")
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            count = 0
            for post in profile.get_posts():
                if max_posts and count >= max_posts:
                    break
                self.loader.download_post(post, target=f"downloads/{username}")
                count += 1
                print(f"  Downloaded post {count}/{max_posts if max_posts else '∞'}")
            
            print(f"✓ Successfully downloaded {count} posts to downloads/{username}/")
            
        except instaloader.exceptions.ProfileNotExistsException:
            print(f"✗ Profile @{username} does not exist")
        except instaloader.exceptions.PrivateProfileNotFollowedException:
            print(f"✗ Profile @{username} is private. Please login and follow this account.")
        except Exception as e:
            print(f"✗ Error downloading profile: {e}")
    
    def download_profile_pic(self, username):
        """
        Download profile picture.
        
        Args:
            username (str): Instagram username
        """
        try:
            import requests
            
            print(f"Downloading profile picture of @{username}")
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            os.makedirs(f"downloads/{username}", exist_ok=True)
            
            # Download profile picture manually
            profile_pic_url = profile.profile_pic_url
            response = requests.get(profile_pic_url)
            
            if response.status_code == 200:
                filename = f"downloads/{username}/{username}_profile_pic.jpg"
                with open(filename, 'wb') as f:
                    f.write(response.content)
                print(f"✓ Successfully downloaded profile picture to {filename}")
            else:
                print(f"✗ Failed to download profile picture (HTTP {response.status_code})")
            
        except Exception as e:
            print(f"✗ Error downloading profile picture: {e}")
    
    def download_stories(self, username):
        """
        Download stories from a user (requires login).
        
        Args:
            username (str): Instagram username
        """
        if not self.logged_in:
            print("✗ Login required to download stories")
            return
        
        try:
            print(f"Downloading stories from @{username}")
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            story_count = 0
            for story in self.loader.get_stories(userids=[profile.userid]):
                for item in story.get_items():
                    self.loader.download_storyitem(item, target=f"downloads/{username}/stories")
                    story_count += 1
            
            if story_count > 0:
                print(f"✓ Successfully downloaded {story_count} stories to downloads/{username}/stories/")
            else:
                print(f"No active stories found for @{username}")
                
        except Exception as e:
            print(f"✗ Error downloading stories: {e}")
    
    def download_highlights(self, username):
        """
        Download highlights from a profile.
        
        Args:
            username (str): Instagram username
        """
        try:
            print(f"Downloading highlights from @{username}")
            profile = instaloader.Profile.from_username(self.loader.context, username)
            
            highlight_count = 0
            for highlight in self.loader.get_highlights(profile):
                for item in highlight.get_items():
                    self.loader.download_storyitem(item, target=f"downloads/{username}/highlights/{highlight.title}")
                    highlight_count += 1
            
            if highlight_count > 0:
                print(f"✓ Successfully downloaded {highlight_count} highlights to downloads/{username}/highlights/")
            else:
                print(f"No highlights found for @{username}")
                
        except Exception as e:
            print(f"✗ Error downloading highlights: {e}")


def main():
    """Main function to handle command line arguments."""
    parser = argparse.ArgumentParser(
        description="Instagram Content Downloader",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Download a single post
  python insta_downloader.py --post https://www.instagram.com/p/ABC123/
  
  # Download all posts from a profile
  python insta_downloader.py --profile username
  
  # Download only 10 posts from a profile
  python insta_downloader.py --profile username --max-posts 10
  
  # Download profile picture
  python insta_downloader.py --profile-pic username
  
  # Download stories (requires login)
  python insta_downloader.py --stories username --login
  
  # Download highlights
  python insta_downloader.py --highlights username
        """
    )
    
    parser.add_argument('--post', type=str, help='Download a single post (URL or shortcode)')
    parser.add_argument('--profile', type=str, help='Download all posts from a profile')
    parser.add_argument('--profile-pic', type=str, help='Download profile picture')
    parser.add_argument('--stories', type=str, help='Download stories from a user (requires login)')
    parser.add_argument('--highlights', type=str, help='Download highlights from a profile')
    parser.add_argument('--max-posts', type=int, help='Maximum number of posts to download')
    parser.add_argument('--login', action='store_true', help='Login to Instagram')
    parser.add_argument('--username', type=str, help='Instagram username for login')
    parser.add_argument('--password', type=str, help='Instagram password for login')
    
    args = parser.parse_args()
    
    # Check if at least one action is specified
    if not any([args.post, args.profile, args.profile_pic, args.stories, args.highlights]):
        parser.print_help()
        return
    
    # Create downloads directory
    os.makedirs('downloads', exist_ok=True)
    
    # Initialize downloader
    downloader = InstaDownloader()
    
    # Login if required
    if args.login or args.stories or args.username:
        downloader.login(args.username, args.password)
    
    # Execute requested actions
    if args.post:
        downloader.download_post(args.post)
    
    if args.profile:
        downloader.download_profile(args.profile, args.max_posts)
    
    if args.profile_pic:
        downloader.download_profile_pic(args.profile_pic)
    
    if args.stories:
        downloader.download_stories(args.stories)
    
    if args.highlights:
        downloader.download_highlights(args.highlights)
    
    print("\n✓ All operations completed!")


if __name__ == "__main__":
    main()

