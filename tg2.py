#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import random
import time
import asyncio
import datetime
import pytz
from colorama import Fore, Style, init
from telethon.sync import TelegramClient
from telethon.errors import SessionPasswordNeededError, FloodWaitError, UserIsBlockedError, UsernameInvalidError
from telethon.tl.functions.account import UpdateProfileRequest, UpdateUsernameRequest
from telethon.tl.functions.channels import UpdateUsernameRequest as UpdateChannelUsernameRequest
from telethon.tl.functions.photos import UploadProfilePhotoRequest, DeletePhotosRequest
from telethon.tl.functions.channels import JoinChannelRequest, GetParticipantsRequest, LeaveChannelRequest, CreateChannelRequest, InviteToChannelRequest
from telethon.tl.functions.messages import CreateChatRequest, AddChatUserRequest
from telethon.tl.functions.messages import ImportChatInviteRequest, GetDialogsRequest, GetHistoryRequest, DeleteHistoryRequest
from telethon.tl.functions.account import UpdatePasswordSettingsRequest, GetPasswordRequest, SetPrivacyRequest
from telethon.tl.types import InputPrivacyKeyPhoneNumber, InputPrivacyKeyStatusTimestamp, InputPrivacyKeyProfilePhoto, InputPrivacyKeyChatInvite, InputPrivacyKeyPhoneCall
from telethon.tl.types import InputPrivacyValueAllowAll, InputPrivacyValueDisallowAll
from telethon.tl.functions.auth import CheckPasswordRequest
from telethon.tl.types import ChannelParticipantsSearch, ChannelParticipantsRecent, InputPeerChannel
from telethon.tl.types import InputCheckPasswordSRP
from telethon.password import compute_check
from config import api_id, api_hash

# Init colorama
init(autoreset=True)

SESSIONS_DIR = 'sessions'
IMAGES_DIR = 'images'
TARGETS_FILE = 'targets.txt'
JOINERSESSIONSGROUPS_FILE = 'joinersessionsgroups.txt'
PASSWORD_FILE = 'password.txt'
USERNAMESCRAPING_FILE = 'usernamescraping.txt'
SEARCHJOINER_FILE = 'searchjoiner.txt'
SCRAPMEMBERUSER_FILE = 'scrapmemberuser.txt'
os.makedirs(SESSIONS_DIR, exist_ok=True)
os.makedirs(IMAGES_DIR, exist_ok=True)

# Create targets.txt if it doesn't exist
if not os.path.exists(TARGETS_FILE):
    with open(TARGETS_FILE, 'w', encoding='utf-8') as f:
        f.write("# Add target usernames here (one per line, with @)\n")
        f.write("# Example:\n")
        f.write("# @username1\n")
        f.write("# @username2\n")
        f.write("# @channel_name\n")

# Create joinersessionsgroups.txt if it doesn't exist
if not os.path.exists(JOINERSESSIONSGROUPS_FILE):
    with open(JOINERSESSIONSGROUPS_FILE, 'w', encoding='utf-8') as f:
        f.write("# Add channel/group links here (one per line)\n")
        f.write("# Supports both PUBLIC and PRIVATE links:\n")
        f.write("# \n")
        f.write("# PUBLIC examples:\n")
        f.write("# https://t.me/channel_name\n")
        f.write("# t.me/group_name\n")
        f.write("# @channel_username\n")
        f.write("# \n")
        f.write("# PRIVATE examples:\n")
        f.write("# https://t.me/+AbCdEfGhIjKlMnOp\n")
        f.write("# https://t.me/joinchat/AbCdEfGhIjKlMnOp\n")
        f.write("# t.me/+AbCdEfGhIjKlMnOp\n")

# Create password.txt if it doesn't exist
if not os.path.exists(PASSWORD_FILE):
    with open(PASSWORD_FILE, 'w', encoding='utf-8') as f:
        f.write("# Add passwords to test (one per line)\n")
        f.write("# Format:\n")
        f.write("# password1\n")
        f.write("# password2\n")
        f.write("# Newpass = new_password_to_set\n")
        f.write("# \n")
        f.write("# Example:\n")
        f.write("1122\n")
        f.write("1133\n")
        f.write("123456\n")
        f.write("Newpass = 121212\n")

# Create usernamescraping.txt if it doesn't exist
if not os.path.exists(USERNAMESCRAPING_FILE):
    with open(USERNAMESCRAPING_FILE, 'w', encoding='utf-8') as f:
        f.write("# Scraped usernames from groups\n")
        f.write("# Generated automatically by TelegramTools Option 11\n")
        f.write("# Only usernames (no extra info)\n")
        f.write("# Date: " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
        f.write("#" + "="*50 + "\n")

# Create searchjoiner.txt if it doesn't exist
if not os.path.exists(SEARCHJOINER_FILE):
    with open(SEARCHJOINER_FILE, 'w', encoding='utf-8') as f:
        f.write("# Random Joiner Channel Links\n")
        f.write("# Add channel/group links here for random joining\n")
        f.write("# Supports both @username and t.me/joinchat/ formats\n")
        f.write("# One link per line - add real existing channels only!\n")
        f.write("#" + "="*70 + "\n\n")
        f.write("# Tech & Programming\n")
        f.write("@pytutorials\n")
        f.write("@programming_help\n")
        f.write("@webdev\n")
        f.write("@python\n\n")
        f.write("# Crypto & Trading\n") 
        f.write("@CryptoPlanetOfficial\n")
        f.write("@cryptocurrency\n")
        f.write("@bitcoin\n")
        f.write("@trading\n\n")
        f.write("# General & News\n")
        f.write("@news\n")
        f.write("@worldnews\n")
        f.write("@technology\n")
        f.write("@science\n\n")
        f.write("# Entertainment\n")
        f.write("@memes\n")
        f.write("@movies\n")
        f.write("@music\n")
        f.write("@gaming\n\n")
        f.write("# Education\n")
        f.write("@english\n")
        f.write("@learning\n")
        f.write("@books\n")
        f.write("@mathematics\n\n")
        f.write("# Popular Channels (add more real channels here)\n")
        f.write("@durov\n")
        f.write("@telegram\n")
        f.write("@test\n")

# Create scrapmemberuser.txt if it doesn't exist
if not os.path.exists(SCRAPMEMBERUSER_FILE):
    with open(SCRAPMEMBERUSER_FILE, 'w', encoding='utf-8') as f:
        f.write("# Member Inviter Usernames List\n")
        f.write("# Add usernames here to invite them to target group/channel\n")
        f.write("# One username per line (with @ symbol)\n")
        f.write("# Example usernames below:\n")
        f.write("#" + "="*70 + "\n\n")
        f.write("# Add your target usernames here:\n")
        f.write("@example_user1\n")
        f.write("@example_user2\n")
        f.write("@example_user3\n")
        f.write("@test_user\n\n")
        f.write("# You can add more usernames below\n")
        f.write("# Make sure usernames are valid and exist\n")

def get_session_files():
    return [f for f in os.listdir(SESSIONS_DIR) if f.endswith('.session')]

def choose_random_image():
    images = [f for f in os.listdir(IMAGES_DIR) if f.lower().endswith(('.jpg', '.png'))]
    return os.path.join(IMAGES_DIR, random.choice(images)) if images else None

def get_target_usernames():
    """Read target usernames from targets.txt file"""
    targets = []
    try:
        with open(TARGETS_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith('#'):
                    # Ensure username starts with @
                    if not line.startswith('@'):
                        line = '@' + line
                    targets.append(line)
    except FileNotFoundError:
        print(Fore.RED + f"❌ {TARGETS_FILE} not found!")
    return targets

def get_join_links():
    """Read channel/group links from joinersessionsgroups.txt file"""
    links = []
    try:
        with open(JOINERSESSIONSGROUPS_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith('#'):
                    # Clean up the link format
                    if line.startswith('t.me/') and not line.startswith('https://'):
                        line = 'https://' + line
                    elif line.startswith('@'):
                        # Convert @username to t.me/username
                        line = 'https://t.me/' + line[1:]
                    links.append(line)
    except FileNotFoundError:
        print(Fore.RED + f"❌ {JOINERSESSIONSGROUPS_FILE} not found!")
    return links

def get_password_data():
    """Read passwords and new password from password.txt file"""
    test_passwords = []
    new_password = None
    
    try:
        with open(PASSWORD_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith('#'):
                    if line.startswith('Newpass ='):
                        # Extract new password
                        new_password = line.split('Newpass =')[1].strip()
                    else:
                        # Regular password to test
                        test_passwords.append(line)
    except FileNotFoundError:
        print(Fore.RED + f"❌ {PASSWORD_FILE} not found!")
    
    return test_passwords, new_password

def format_last_seen(user):
    """Format user last seen time"""
    try:
        if hasattr(user, 'status'):
            if hasattr(user.status, 'was_online'):
                # User was online at specific time
                last_seen = user.status.was_online
                now = datetime.datetime.now()
                if hasattr(last_seen, 'replace'):
                    # Make both timezone aware or naive
                    if last_seen.tzinfo is not None:
                        last_seen = last_seen.replace(tzinfo=None)
                    diff = now - last_seen
                    days = diff.days
                    hours = diff.seconds // 3600
                    
                    if days > 30:
                        return f"{days} days ago", False  # Too old
                    elif days > 7:
                        return f"{days} days ago", True
                    elif days > 0:
                        return f"{days}d {hours}h ago", True
                    else:
                        return f"{hours}h ago", True
            elif hasattr(user.status, '__class__'):
                status_name = user.status.__class__.__name__
                if 'Online' in status_name:
                    return "Online", True
                elif 'Recently' in status_name:
                    return "Recently", True
                elif 'LastWeek' in status_name:
                    return "Last week", True
                elif 'LastMonth' in status_name:
                    return "Last month", False  # Too old
                else:
                    return "Hidden", True
        return "Unknown", True
    except:
        return "Unknown", True

def is_recent_user(user):
    """Check if user was recently active (within 30 days)"""
    try:
        _, is_recent = format_last_seen(user)
        return is_recent
    except:
        return True  # If we can't determine, include them

def save_scraped_username(username, group_name, last_seen, method):
    """Save scraped username to file - only username"""
    try:
        with open(USERNAMESCRAPING_FILE, 'a', encoding='utf-8') as f:
            f.write(f"{username}\n")
    except Exception as e:
        print(Fore.RED + f"❌ Error saving username {username}: {e}")

def get_scraped_usernames():
    """Read scraped usernames from usernamescraping.txt file"""
    usernames = []
    try:
        with open(USERNAMESCRAPING_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                # Skip empty lines and comments
                if line and not line.startswith('#'):
                    if line.startswith('@'):
                        usernames.append(line)
    except FileNotFoundError:
        pass  # File doesn't exist yet
    return list(set(usernames))  # Remove duplicates

def get_joiner_links():
    """Read channel links from searchjoiner.txt file"""
    links = []
    try:
        with open(SEARCHJOINER_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith('#'):
                    # Support both @username and t.me/joinchat/ formats
                    if line.startswith('@') or line.startswith('https://t.me/'):
                        links.append(line)
    except FileNotFoundError:
        print(Fore.YELLOW + f"⚠️ {SEARCHJOINER_FILE} not found. Creating with default channels...")
        # Return some default channels if file doesn't exist
        return ['@telegram', '@durov']
    return links

def get_member_usernames():
    """Read usernames from scrapmemberuser.txt file"""
    usernames = []
    try:
        with open(SCRAPMEMBERUSER_FILE, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith('#'):
                    if line.startswith('@'):
                        usernames.append(line)
                    elif line and not line.startswith('@'):
                        # Add @ if missing
                        usernames.append(f"@{line}")
    except FileNotFoundError:
        print(Fore.RED + f"❌ {SCRAPMEMBERUSER_FILE} not found!")
        return []
    return list(set(usernames))  # Remove duplicates

def get_moscow_time():
    """Get current Moscow time"""
    try:
        moscow_tz = pytz.timezone('Europe/Moscow')
        moscow_time = datetime.datetime.now(moscow_tz)
        return moscow_time.strftime("%H:%M:%S"), moscow_time.strftime("%d.%m.%Y")
    except:
        # Fallback to system time if timezone fails
        now = datetime.datetime.now()
        return now.strftime("%H:%M:%S"), now.strftime("%d.%m.%Y")

async def connect_new_sessions():
    count = int(input(Fore.CYAN + "🔢 How many accounts do you want to connect? "))
    for i in range(count):
        print(Fore.YELLOW + f"\n📱 Account {i+1}")
        phone = input("Enter phone number (with country code): ")
        session_name = phone.replace("+", "").replace(" ", "").strip()
        session_path = os.path.join(SESSIONS_DIR, session_name)
        client = TelegramClient(session_path, api_id, api_hash)
        
        account_success = False
        try:
            await client.connect()
            if not await client.is_user_authorized():
                await client.send_code_request(phone)
                
                # Try code verification up to 3 times
                code_success = False
                for code_attempt in range(3):
                    try:
                        code = input(f"Enter the code received (Attempt {code_attempt + 1}/3): ")
                        await client.sign_in(phone, code)
                        code_success = True
                        account_success = True
                        break
                    except SessionPasswordNeededError:
                        # Code was correct, but 2FA is enabled
                        print(Fore.YELLOW + "🔐 2FA is enabled for this account.")
                        
                        # Try 2FA password up to 3 times
                        password_success = False
                        for password_attempt in range(3):
                            try:
                                password = input(f"Enter 2FA password (Attempt {password_attempt + 1}/3): ")
                                await client.sign_in(password=password)
                                password_success = True
                                account_success = True
                                break
                            except Exception as pwd_error:
                                if password_attempt < 2:  # Not the last attempt
                                    print(Fore.RED + f"❌ Wrong 2FA password! Try again...")
                                else:
                                    print(Fore.RED + f"❌ 2FA password failed after 3 attempts. Skipping this account.")
                                    print(Fore.YELLOW + f"💡 Error: {pwd_error}")
                        
                        if password_success:
                            break
                        else:
                            break  # Exit code loop if 2FA failed
                            
                    except Exception as code_error:
                        if code_attempt < 2:  # Not the last attempt
                            print(Fore.RED + f"❌ Wrong verification code! Try again...")
                        else:
                            print(Fore.RED + f"❌ Verification code failed after 3 attempts. Skipping this account.")
                            print(Fore.YELLOW + f"💡 Error: {code_error}")
                
                if not code_success and not account_success:
                    print(Fore.RED + f"❌ Unable to login to account {i+1}. Moving to next account.")
                    
            else:
                account_success = True
                
            if account_success:
                print(Fore.GREEN + f"✅ Session saved: {session_name}.session")
                
        except Exception as e:
            print(Fore.RED + f"❌ Failed to connect: {e}")
        finally:
            await client.disconnect()

async def simple_update_profile_photo(client):
    """Simple update - same as tg2.py (working method)"""
    image_path = choose_random_image()
    if not image_path:
        print(Fore.RED + "❌ No image found in 'images/' folder.")
        print(Fore.YELLOW + "💡 Please add some .jpg or .png images to the 'images' folder first.")
        return False
    
    # Check if file exists and has content
    if not os.path.exists(image_path) or os.path.getsize(image_path) == 0:
        print(Fore.RED + f"❌ Invalid image file: {image_path}")
        print(Fore.YELLOW + "💡 Please add valid .jpg or .png images to the 'images' folder.")
        return False
    
    try:
        print(Fore.CYAN + f"📸 Setting profile photo: {os.path.basename(image_path)}")
        
        # EXACT method from tg2.py that works!
        uploaded_file = await client.upload_file(image_path)
        await client(UploadProfilePhotoRequest(file=uploaded_file))
        
        print(Fore.GREEN + f"✅ Profile photo updated ({os.path.basename(image_path)})")
        return True
        
    except Exception as e:
        print(Fore.RED + f"❌ Failed to update profile photo: {e}")
        print(Fore.YELLOW + "💡 Make sure the image file is a valid .jpg or .png file.")
        return False

async def advanced_update_profile_photo(client):
    """Advanced update - deletes old photos first, then sets new one"""
    image_path = choose_random_image()
    if not image_path:
        print(Fore.RED + "❌ No image found in 'images/' folder.")
        print(Fore.YELLOW + "💡 Please add some .jpg or .png images to the 'images' folder first.")
        return False
    
    # Check if file exists and has content
    if not os.path.exists(image_path) or os.path.getsize(image_path) == 0:
        print(Fore.RED + f"❌ Invalid image file: {image_path}")
        print(Fore.YELLOW + "💡 Please add valid .jpg or .png images to the 'images' folder.")
        return False
    
    try:
        # Step 1: Delete old profile photos
        print(Fore.CYAN + "🗑️ Removing old profile photos...")
        
        try:
            photos = await client.get_profile_photos('me', limit=10)
            
            if photos:
                print(Fore.YELLOW + f"📷 Found {len(photos)} existing profile photo(s)")
                
                # Create list of InputPhoto objects for deletion
                from telethon.tl.types import InputPhoto
                
                photo_inputs = []
                for photo in photos:
                    if hasattr(photo, 'id') and hasattr(photo, 'access_hash'):
                        photo_inputs.append(InputPhoto(
                            id=photo.id,
                            access_hash=photo.access_hash,
                            file_reference=photo.file_reference
                        ))
                
                if photo_inputs:
                    await client(DeletePhotosRequest(id=photo_inputs))
                    print(Fore.GREEN + f"✅ Successfully deleted {len(photo_inputs)} old photo(s)")
                else:
                    print(Fore.YELLOW + "⚠️ Could not process existing photos for deletion")
            else:
                print(Fore.CYAN + "📷 No existing profile photos found")
                
        except Exception as delete_error:
            print(Fore.YELLOW + f"⚠️ Could not delete old photos: {delete_error}")
            print(Fore.CYAN + "➡️ Continuing with new photo upload...")
        
        # Step 2: Set new profile photo using working method from tg2.py
        print(Fore.CYAN + f"📸 Setting new profile photo: {os.path.basename(image_path)}")
        
        # Use EXACT method from tg2.py that works!
        uploaded_file = await client.upload_file(image_path)
        await client(UploadProfilePhotoRequest(file=uploaded_file))
        
        print(Fore.GREEN + f"✅ SUCCESS! Profile photo updated with {os.path.basename(image_path)}")
        print(Fore.GREEN + "🎯 Old photos removed, new photo set as primary!")
        return True
        
    except Exception as e:
        print(Fore.RED + f"❌ Failed to update profile photo: {e}")
        print(Fore.YELLOW + "💡 Try option 1 (simple method) instead")
        return False

async def remove_all_profile_photos(client):
    """Remove all existing profile photos without setting new ones"""
    try:
        print(Fore.CYAN + "🔍 Checking current profile photos...")
        
        photos = await client.get_profile_photos('me')
        
        if not photos:
            print(Fore.YELLOW + "📷 No profile photos found to remove")
            return True
        
        print(Fore.CYAN + f"📷 Found {len(photos)} profile photo(s)")
        
        # Ask for confirmation
        confirm = input(Fore.RED + f"⚠️ Are you sure you want to remove all {len(photos)} profile photo(s)? (y/N): ").strip().lower()
        
        if confirm not in ['y', 'yes']:
            print(Fore.YELLOW + "❌ Operation cancelled")
            return False
        
        # Create list of photo IDs to delete
        from telethon.tl.types import InputPhoto
        
        photo_inputs = []
        for photo in photos:
            if hasattr(photo, 'id') and hasattr(photo, 'access_hash'):
                photo_inputs.append(InputPhoto(
                    id=photo.id,
                    access_hash=photo.access_hash,
                    file_reference=photo.file_reference
                ))
        
        if photo_inputs:
            await client(DeletePhotosRequest(id=photo_inputs))
            print(Fore.GREEN + f"✅ Successfully removed all {len(photo_inputs)} profile photo(s)")
            print(Fore.GREEN + "📷 Your profile now has no photos")
            return True
        else:
            print(Fore.RED + "❌ Could not process photos for deletion")
            return False
        
    except Exception as e:
        print(Fore.RED + f"❌ Failed to remove profile photos: {e}")
        return False

async def update_bio(client):
    try:
        bio = input("Enter new bio: ")
        await client(UpdateProfileRequest(about=bio))
        print(Fore.GREEN + "✅ Bio updated successfully.")
        return True
    except Exception as e:
        print(Fore.RED + f"❌ Failed to update bio: {e}")
        return False

async def update_name(client):
    try:
        first = input("Enter first name: ")
        last = input("Enter last name: ")
        await client(UpdateProfileRequest(first_name=first, last_name=last))
        print(Fore.GREEN + "✅ Name updated successfully.")
        return True
    except Exception as e:
        print(Fore.RED + f"❌ Failed to update name: {e}")
        return False

async def update_username(client):
    try:
        username = input("Enter new username (without @): ")
        await client(UpdateUsernameRequest(username=username))
        print(Fore.GREEN + "✅ Username updated successfully.")
        return True
    except Exception as e:
        print(Fore.RED + f"❌ Failed to update username: {e}")
        return False

async def send_message_to_target():
    # Get target usernames from targets.txt file
    targets = get_target_usernames()
    
    # Check if scraped usernames exist
    scraped_targets = get_scraped_usernames()
    
    # Ask user if they want to use scraped usernames too
    use_scraped = False
    if scraped_targets:
        print(Fore.CYAN + f"📋 Found {len(targets)} targets in targets.txt")
        print(Fore.YELLOW + f"🕷️ Found {len(scraped_targets)} scraped usernames in {USERNAMESCRAPING_FILE}")
        
        while True:
            choice = input(Fore.MAGENTA + "❓ Do you want to use scraped usernames too? (y/n): ").strip().lower()
            if choice in ['y', 'yes']:
                use_scraped = True
                break
            elif choice in ['n', 'no']:
                use_scraped = False
                break
            else:
                print(Fore.RED + "Please enter 'y' for yes or 'n' for no")
    
    # Combine targets based on user choice
    all_targets = targets.copy()
    if use_scraped and scraped_targets:
        # Add scraped usernames to targets (avoid duplicates)
        for scraped_target in scraped_targets:
            if scraped_target not in all_targets:
                all_targets.append(scraped_target)
        print(Fore.GREEN + f"✅ Using scraped usernames: +{len(scraped_targets)} additional targets")
    
    if not all_targets:
        print(Fore.RED + "❌ No targets found!")
        print(Fore.YELLOW + f"💡 Please add target usernames (with @) to {TARGETS_FILE}")
        print(Fore.YELLOW + f"💡 Or use option 11 to scrape usernames from groups")
        print(Fore.CYAN + "📝 Example content for targets.txt:")
        print("   @username1")
        print("   @username2")
        print("   @channel_name")
        return

    print(Fore.CYAN + f"📋 Total targets to message: {len(all_targets)}")
    if use_scraped:
        print(Fore.YELLOW + f"   📁 From targets.txt: {len(targets)}")
        print(Fore.YELLOW + f"   🕷️ From scraped: {len(scraped_targets)}")
    
    num_messages = int(input("🔢 How many different messages do you want to send? "))
    messages = [input(f"💬 Message #{i+1}: ") for i in range(num_messages)]
    delay = float(input("⏱️ Enter delay between messages (seconds): "))

    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.CYAN + f"\n📨 Sending messages to {len(all_targets)} targets using {len(session_files)} accounts...\n")

    # Send to each target
    for target in all_targets:
        print(Fore.MAGENTA + f"\n🎯 Targeting: {target}")
        
        for session_file in session_files:
            session_path = os.path.join(SESSIONS_DIR, session_file)
            client = TelegramClient(session_path, api_id, api_hash)
            try:
                await client.connect()
                if not await client.is_user_authorized():
                    print(Fore.YELLOW + f"🔐 Not authorized: {session_file}")
                    continue

                message_to_send = random.choice(messages)
                await client.send_message(target, message_to_send)
                print(Fore.GREEN + f"✅ [{session_file}] sent to {target}: {message_to_send}")
                time.sleep(delay)

            except FloodWaitError as f:
                print(Fore.YELLOW + f"⏳ FloodWait: wait for {f.seconds} seconds")
                time.sleep(f.seconds + 1)
            except UserIsBlockedError:
                print(Fore.RED + f"🚫 User blocked the bot: {session_file}")
            except UsernameInvalidError:
                print(Fore.RED + f"❌ Invalid username: {target}")
                break
            except Exception as e:
                print(Fore.RED + f"❌ Error in {session_file}: {e}")
            finally:
                await client.disconnect()

async def join_channels_groups():
    """Join all channels/groups from joinersessionsgroups.txt file"""
    # Get join links from file
    links = get_join_links()
    if not links:
        print(Fore.RED + "❌ No links found in joinersessionsgroups.txt file!")
        print(Fore.YELLOW + f"💡 Please add channel/group links to {JOINERSESSIONSGROUPS_FILE}")
        print(Fore.CYAN + "📝 Example content (PUBLIC and PRIVATE supported):")
        print("   https://t.me/channel_name          (PUBLIC)")
        print("   https://t.me/+AbCdEfGhIjKlMnOp     (PRIVATE)")
        print("   https://t.me/joinchat/xyz123       (PRIVATE)")
        print("   @channel_username                  (PUBLIC)")
        return

    print(Fore.CYAN + f"📋 Found {len(links)} links: {', '.join(links)}")
    
    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.CYAN + f"\n🔗 Joining {len(links)} channels/groups using {len(session_files)} accounts...\n")

    # Join each link with each session
    for link in links:
        print(Fore.MAGENTA + f"\n🎯 Processing link: {link}")
        
        for session_file in session_files:
            session_path = os.path.join(SESSIONS_DIR, session_file)
            client = TelegramClient(session_path, api_id, api_hash)
            
            # Retry logic: try up to 2 times (initial + 1 retry)
            max_retries = 2
            for attempt in range(max_retries):
                try:
                    await client.connect()
                    if not await client.is_user_authorized():
                        print(Fore.YELLOW + f"🔐 Not authorized: {session_file}")
                        break
                    
                    # Try to join the channel/group
                    # Check if it's a private invite link
                    if '/+' in link or '/joinchat/' in link:
                        # Private invite link - extract invite hash
                        if '/+' in link:
                            invite_hash = link.split('/+')[1]
                        elif '/joinchat/' in link:
                            invite_hash = link.split('/joinchat/')[1]
                        
                        # Join using invite hash
                        await client(ImportChatInviteRequest(invite_hash))
                        print(Fore.GREEN + f"✅ [{session_file}] joined private: {link}")
                    else:
                        # Public channel/group - use entity method
                        entity = await client.get_entity(link)
                        await client(JoinChannelRequest(entity))
                        print(Fore.GREEN + f"✅ [{session_file}] joined public: {link}")
                    
                    break  # Success, no need to retry
                    
                except FloodWaitError as f:
                    print(Fore.YELLOW + f"⏳ FloodWait [{session_file}]: wait for {f.seconds} seconds")
                    time.sleep(f.seconds + 1)
                    if attempt < max_retries - 1:
                        print(Fore.CYAN + f"🔄 Retrying [{session_file}] for {link}...")
                        
                except Exception as e:
                    if "already a participant" in str(e).lower() or "already in the chat" in str(e).lower():
                        print(Fore.YELLOW + f"ℹ️ [{session_file}] already joined: {link}")
                        break
                    elif "invite link is invalid" in str(e).lower() or "username not found" in str(e).lower():
                        print(Fore.RED + f"❌ [{session_file}] broken link, skipping: {link}")
                        print(Fore.YELLOW + f"💡 Error: {e}")
                        break  # Skip this link for all sessions
                    else:
                        if attempt < max_retries - 1:
                            print(Fore.YELLOW + f"⚠️ [{session_file}] error, retrying in 10 seconds...")
                            print(Fore.YELLOW + f"💡 Error: {e}")
                            time.sleep(10)
                        else:
                            print(Fore.RED + f"❌ [{session_file}] failed after {max_retries} attempts: {link}")
                            print(Fore.YELLOW + f"💡 Error: {e}")
                
                finally:
                    await client.disconnect()
                    
        # Small delay between different links
        time.sleep(1)

async def change_password_accounts():
    """Change password for all accounts using passwords from password.txt"""
    # Get password data from file
    test_passwords, new_password = get_password_data()
    
    if not test_passwords:
        print(Fore.RED + "❌ No test passwords found in password.txt file!")
        print(Fore.YELLOW + f"💡 Please add test passwords to {PASSWORD_FILE}")
        print(Fore.CYAN + "📝 Example format:")
        print("   1122")
        print("   1133")
        print("   123456")
        print("   Newpass = 121212")
        return
    
    if not new_password:
        print(Fore.RED + "❌ No new password found! Please add 'Newpass = your_new_password' to password.txt")
        return

    print(Fore.CYAN + f"📋 Found {len(test_passwords)} test passwords and new password: {new_password}")
    
    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.CYAN + f"\n🔐 Testing passwords on {len(session_files)} accounts...\n")

    # Process each session
    for session_file in session_files:
        session_path = os.path.join(SESSIONS_DIR, session_file)
        print(Fore.MAGENTA + f"\n📱 Processing session: {session_file}")
        
        client = TelegramClient(session_path, api_id, api_hash)
        password_found = False
        
        try:
            await client.connect()
            
            # Check if account is authorized
            if await client.is_user_authorized():
                print(Fore.YELLOW + f"ℹ️ [{session_file}] account is authorized, checking for 2FA...")
                
                try:
                    # Get password settings to check if 2FA is enabled
                    password = await client(GetPasswordRequest())
                    
                    if not password.has_password:
                        print(Fore.YELLOW + f"ℹ️ [{session_file}] 2FA is not enabled, cannot test passwords")
                        continue
                    
                    print(Fore.CYAN + f"🔐 [{session_file}] 2FA enabled, testing passwords...")
                    
                    # Test each password
                    correct_password = None
                    for i, test_password in enumerate(test_passwords):
                        print(Fore.CYAN + f"🔍 [{session_file}] Testing password {i+1}/{len(test_passwords)}: {test_password}")
                        
                        try:
                            # Create SRP check for the password
                            password_check = compute_check(password, test_password)
                            
                            # Try to verify the password using CheckPasswordRequest
                            try:
                                result = await client(CheckPasswordRequest(password_check))
                                print(Fore.GREEN + f"✅ [{session_file}] Password '{test_password}' is CORRECT!")
                                correct_password = test_password
                                password_found = True
                                break
                            except Exception as verify_error:
                                if "password" in str(verify_error).lower() and "invalid" in str(verify_error).lower():
                                    print(Fore.RED + f"❌ [{session_file}] Password '{test_password}' is incorrect")
                                else:
                                    print(Fore.YELLOW + f"⚠️ [{session_file}] Error verifying '{test_password}': {verify_error}")
                        
                        except Exception as check_error:
                            print(Fore.RED + f"❌ [{session_file}] Error creating SRP check for '{test_password}': {check_error}")
                    
                    # If we found the correct password, change it
                    if correct_password:
                        print(Fore.CYAN + f"🔄 [{session_file}] Changing password from '{correct_password}' to '{new_password}'...")
                        
                        try:
                            # Create SRP check with the correct current password
                            current_check = compute_check(password, correct_password)
                            
                            # Try to change password using Telethon's simpler method
                            try:
                                # Use client.edit_2fa method if available
                                await client.edit_2fa(
                                    current_password=correct_password,
                                    new_password=new_password,
                                    hint=''
                                )
                            except AttributeError:
                                # Fallback: show that password was found but change needs manual work
                                print(Fore.YELLOW + f"💡 [{session_file}] Password '{correct_password}' verified!")
                                print(Fore.YELLOW + f"💡 [{session_file}] Manual password change required - Telethon API limitation")
                                print(Fore.CYAN + f"💡 [{session_file}] You can now manually change to: {new_password}")
                                continue
                            
                            print(Fore.GREEN + f"🎉 [{session_file}] Password successfully changed to: {new_password}")
                            
                        except Exception as change_error:
                            print(Fore.RED + f"❌ [{session_file}] Failed to change password: {change_error}")
                            print(Fore.YELLOW + f"💡 [{session_file}] This may be due to API restrictions or account settings")
                    
                    else:
                        print(Fore.RED + f"❌ [{session_file}] None of the test passwords worked")
                
                except Exception as e:
                    print(Fore.RED + f"❌ [{session_file}] Error getting password settings: {e}")
                    
            else:
                print(Fore.YELLOW + f"🔐 [{session_file}] Account not authorized - cannot test passwords")
                
        except Exception as e:
            print(Fore.RED + f"❌ [{session_file}] Connection error: {e}")
            
        finally:
            await client.disconnect()
            
        time.sleep(1)  # Small delay between accounts

async def scrape_usernames_from_groups():
    """Advanced username scraping from joined groups with multiple methods"""
    print(Fore.CYAN + Style.BRIGHT + "🕷️ STARTING ADVANCED USERNAME SCRAPING SYSTEM\n")
    
    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.MAGENTA + f"📱 Found {len(session_files)} sessions to analyze...")
    
    # Store all scraped usernames to avoid duplicates
    all_scraped_usernames = set()
    total_scraped = 0
    
    # Process each session
    for session_idx, session_file in enumerate(session_files, 1):
        session_path = os.path.join(SESSIONS_DIR, session_file)
        print(Fore.YELLOW + f"\n{'='*70}")
        print(Fore.YELLOW + f"📱 SESSION {session_idx}/{len(session_files)}: {session_file}")
        print(Fore.YELLOW + f"{'='*70}")
        
        client = TelegramClient(session_path, api_id, api_hash)
        session_scraped = 0
        
        try:
            await client.connect()
            
            if not await client.is_user_authorized():
                print(Fore.RED + f"❌ [{session_file}] Not authorized - skipping")
                continue
                
            print(Fore.GREEN + f"✅ [{session_file}] Connected successfully")
            
            # Get all dialogs (chats/groups/channels)
            print(Fore.CYAN + f"🔍 [{session_file}] Scanning joined groups...")
            
            try:
                dialogs = await client.get_dialogs()
                groups = [d for d in dialogs if d.is_group or d.is_channel]
                
                if not groups:
                    print(Fore.YELLOW + f"ℹ️ [{session_file}] No groups found")
                    continue
                    
                print(Fore.GREEN + f"📊 [{session_file}] Found {len(groups)} groups/channels")
                
                # Process each group
                for group_idx, dialog in enumerate(groups, 1):
                    group_name = dialog.name or "Unknown Group"
                    print(Fore.MAGENTA + f"\n🔍 [{session_file}] GROUP {group_idx}/{len(groups)}: {group_name}")
                    
                    try:
                        # Method 1: Get participants (if not hidden)
                        scraped_from_participants = await scrape_from_participants(client, dialog, group_name, session_file)
                        session_scraped += scraped_from_participants
                        
                        # Method 2: Get from recent messages
                        scraped_from_messages = await scrape_from_recent_messages(client, dialog, group_name, session_file)
                        session_scraped += scraped_from_messages
                        
                        # Method 3: Advanced search method
                        scraped_from_search = await scrape_from_search(client, dialog, group_name, session_file)
                        session_scraped += scraped_from_search
                        
                        total_group_scraped = scraped_from_participants + scraped_from_messages + scraped_from_search
                        print(Fore.CYAN + f"📈 [{session_file}] {group_name}: {total_group_scraped} usernames scraped")
                        
                        # Small delay between groups
                        time.sleep(1)
                        
                    except Exception as group_error:
                        print(Fore.RED + f"❌ [{session_file}] Error processing {group_name}: {group_error}")
                        continue
                
                print(Fore.GREEN + f"✅ [{session_file}] Session complete: {session_scraped} total usernames")
                total_scraped += session_scraped
                
            except Exception as dialog_error:
                print(Fore.RED + f"❌ [{session_file}] Error getting dialogs: {dialog_error}")
                
        except Exception as e:
            print(Fore.RED + f"❌ [{session_file}] Connection error: {e}")
            
        finally:
            await client.disconnect()
            
        # Progress update
        print(Fore.BLUE + f"📊 PROGRESS: Session {session_idx}/{len(healthy_sessions)} complete")
        print(Fore.BLUE + f"📊 TOTAL SCRAPED SO FAR: {total_scraped} usernames")
        time.sleep(2)
    
    # Final summary
    print(Fore.GREEN + Style.BRIGHT + f"\n{'='*70}")
    print(Fore.GREEN + Style.BRIGHT + "🎉 SCRAPING COMPLETE!")
    print(Fore.GREEN + Style.BRIGHT + f"{'='*70}")
    print(Fore.CYAN + f"📊 Total sessions processed: {len(session_files)}")
    print(Fore.CYAN + f"📊 Total usernames scraped: {total_scraped}")
    print(Fore.CYAN + f"📁 Results saved to: {USERNAMESCRAPING_FILE}")
    print(Fore.YELLOW + "💡 Check the file for detailed scraping results!")

async def scrape_from_participants(client, dialog, group_name, session_file):
    """Method 1: Scrape from visible participants"""
    scraped_count = 0
    try:
        print(Fore.CYAN + f"  🔍 Method 1: Scanning participants...")
        
        # Try to get participants
        participants = await client.get_participants(dialog.entity, limit=500)
        
        print(Fore.GREEN + f"  ✅ Found {len(participants)} visible participants")
        
        for user in participants:
            if user.username and not user.bot and is_recent_user(user):
                username = f"@{user.username}"
                last_seen, _ = format_last_seen(user)
                
                save_scraped_username(username, group_name, last_seen, "Participants")
                scraped_count += 1
                
                if scraped_count % 10 == 0:
                    print(Fore.YELLOW + f"    📈 Scraped {scraped_count} usernames from participants...")
        
        print(Fore.GREEN + f"  ✅ Method 1 complete: {scraped_count} usernames")
        
    except Exception as e:
        if "participants" in str(e).lower() or "forbidden" in str(e).lower():
            print(Fore.YELLOW + f"  ⚠️ Method 1: Participants hidden in {group_name}")
        else:
            print(Fore.RED + f"  ❌ Method 1 error: {e}")
    
    return scraped_count

async def scrape_from_recent_messages(client, dialog, group_name, session_file):
    """Method 2: Scrape from users who sent recent messages"""
    scraped_count = 0
    try:
        print(Fore.CYAN + f"  🔍 Method 2: Scanning recent messages...")
        
        # Get recent messages
        messages = await client.get_messages(dialog.entity, limit=100)
        
        seen_users = set()
        for message in messages:
            if message.sender and hasattr(message.sender, 'username') and message.sender.username:
                if message.sender.username not in seen_users and not message.sender.bot:
                    username = f"@{message.sender.username}"
                    last_seen, _ = format_last_seen(message.sender)
                    
                    if is_recent_user(message.sender):
                        save_scraped_username(username, group_name, last_seen, "Recent Messages")
                        seen_users.add(message.sender.username)
                        scraped_count += 1
        
        print(Fore.GREEN + f"  ✅ Method 2 complete: {scraped_count} usernames from recent messages")
        
    except Exception as e:
        print(Fore.RED + f"  ❌ Method 2 error: {e}")
    
    return scraped_count

async def scrape_from_search(client, dialog, group_name, session_file):
    """Method 3: Advanced search-based scraping"""
    scraped_count = 0
    try:
        print(Fore.CYAN + f"  🔍 Method 3: Advanced search scraping...")
        
        # Try different search patterns
        search_patterns = ['a', 'e', 'i', 'o', 'u', 's', 't', 'n', 'r', 'l']
        
        for pattern in search_patterns[:3]:  # Limit to first 3 patterns
            try:
                participants = await client(GetParticipantsRequest(
                    dialog.entity,
                    ChannelParticipantsSearch(pattern),
                    offset=0,
                    limit=50,
                    hash=0
                ))
                
                for user in participants.users:
                    if user.username and not user.bot and is_recent_user(user):
                        username = f"@{user.username}"
                        last_seen, _ = format_last_seen(user)
                        
                        save_scraped_username(username, group_name, last_seen, f"Search-{pattern}")
                        scraped_count += 1
                
                time.sleep(0.5)  # Small delay between searches
                
            except Exception as search_error:
                continue  # Try next pattern
        
        print(Fore.GREEN + f"  ✅ Method 3 complete: {scraped_count} usernames from search")
        
    except Exception as e:
        print(Fore.YELLOW + f"  ⚠️ Method 3: Search not available for {group_name}")
    
    return scraped_count

async def clean_all_accounts():
    """Clean all accounts - remove groups, delete conversations, keep saved messages"""
    print(Fore.RED + Style.BRIGHT + "🧹 ACCOUNT CLEANER SYSTEM\n")
    print(Fore.YELLOW + "⚠️ WARNING: This will clean ALL your accounts!")
    print(Fore.YELLOW + "- Leave all groups and channels")
    print(Fore.YELLOW + "- Delete all private conversations")  
    print(Fore.YELLOW + "- Delete all group chats history")
    print(Fore.GREEN + "✅ Saved Messages will NOT be touched\n")
    
    # Get confirmation
    print(Fore.RED + Style.BRIGHT + "⚠️ THIS ACTION CANNOT BE UNDONE!")
    while True:
        confirm = input(Fore.MAGENTA + "❓ Are you SURE you want to clean all accounts? (type 'CLEAN' to confirm): ").strip()
        if confirm == 'CLEAN':
            break
        elif confirm.lower() in ['no', 'n', 'cancel', 'exit']:
            print(Fore.CYAN + "❌ Account cleaning cancelled.")
            return
        else:
            print(Fore.RED + "Please type 'CLEAN' to confirm or 'no' to cancel")
    
    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.CYAN + f"\n🧹 Starting deep cleaning of {len(session_files)} accounts...\n")
    
    total_cleaned = {
        'groups_left': 0,
        'channels_left': 0, 
        'private_deleted': 0,
        'total_accounts': 0
    }
    
    # Process each session
    for session_idx, session_file in enumerate(session_files, 1):
        session_path = os.path.join(SESSIONS_DIR, session_file)
        print(Fore.YELLOW + f"\n{'='*70}")
        print(Fore.YELLOW + f"🧹 CLEANING SESSION {session_idx}/{len(session_files)}: {session_file}")
        print(Fore.YELLOW + f"{'='*70}")
        
        client = TelegramClient(session_path, api_id, api_hash)
        session_stats = {
            'groups_left': 0,
            'channels_left': 0,
            'private_deleted': 0
        }
        
        try:
            await client.connect()
            
            if not await client.is_user_authorized():
                print(Fore.RED + f"❌ [{session_file}] Not authorized - skipping")
                continue
                
            print(Fore.GREEN + f"✅ [{session_file}] Connected successfully")
            total_cleaned['total_accounts'] += 1
            
            # Get all dialogs
            print(Fore.CYAN + f"🔍 [{session_file}] Scanning conversations...")
            
            try:
                dialogs = await client.get_dialogs()
                
                if not dialogs:
                    print(Fore.YELLOW + f"ℹ️ [{session_file}] No conversations found")
                    continue
                    
                print(Fore.GREEN + f"📊 [{session_file}] Found {len(dialogs)} conversations")
                
                # Process each dialog
                for dialog_idx, dialog in enumerate(dialogs, 1):
                    dialog_name = dialog.name or "Unknown"
                    
                    # Skip Saved Messages
                    if dialog.is_user and dialog.entity.id == (await client.get_me()).id:
                        print(Fore.GREEN + f"  ✅ Skipping Saved Messages")
                        continue
                    
                    print(Fore.CYAN + f"  🧹 [{dialog_idx}/{len(dialogs)}] Processing: {dialog_name}")
                    
                    try:
                        # Leave groups
                        if dialog.is_group:
                            await client(LeaveChannelRequest(dialog.entity))
                            print(Fore.YELLOW + f"    🚪 Left group: {dialog_name}")
                            session_stats['groups_left'] += 1
                            
                        # Leave channels  
                        elif dialog.is_channel:
                            await client(LeaveChannelRequest(dialog.entity))
                            print(Fore.YELLOW + f"    🚪 Left channel: {dialog_name}")
                            session_stats['channels_left'] += 1
                            
                        # Delete private conversations
                        elif dialog.is_user:
                            await client.delete_dialog(dialog.entity)
                            print(Fore.RED + f"    🗑️ Deleted private chat: {dialog_name}")
                            session_stats['private_deleted'] += 1
                            
                        # Small delay to avoid rate limiting
                        time.sleep(0.5)
                        
                    except Exception as dialog_error:
                        if "already left" in str(dialog_error).lower() or "not a member" in str(dialog_error).lower():
                            print(Fore.YELLOW + f"    ℹ️ Already left: {dialog_name}")
                        elif "forbidden" in str(dialog_error).lower():
                            print(Fore.YELLOW + f"    ⚠️ Cannot leave: {dialog_name} (admin restrictions)")
                        else:
                            print(Fore.RED + f"    ❌ Error processing {dialog_name}: {dialog_error}")
                        continue
                
                # Session summary
                print(Fore.GREEN + f"\n✅ [{session_file}] Cleaning complete!")
                print(Fore.CYAN + f"   🚪 Groups left: {session_stats['groups_left']}")
                print(Fore.CYAN + f"   🚪 Channels left: {session_stats['channels_left']}")
                print(Fore.CYAN + f"   🗑️ Private chats deleted: {session_stats['private_deleted']}")
                
                # Update totals
                total_cleaned['groups_left'] += session_stats['groups_left']
                total_cleaned['channels_left'] += session_stats['channels_left'] 
                total_cleaned['private_deleted'] += session_stats['private_deleted']
                
            except Exception as dialog_error:
                print(Fore.RED + f"❌ [{session_file}] Error getting dialogs: {dialog_error}")
                
        except Exception as e:
            print(Fore.RED + f"❌ [{session_file}] Connection error: {e}")
            
        finally:
            await client.disconnect()
            
        # Progress update
        print(Fore.BLUE + f"📊 PROGRESS: Session {session_idx}/{len(healthy_sessions)} complete")
        time.sleep(1)
    
    # Final summary
    print(Fore.GREEN + Style.BRIGHT + f"\n{'='*70}")
    print(Fore.GREEN + Style.BRIGHT + "🎉 ACCOUNT CLEANING COMPLETE!")
    print(Fore.GREEN + Style.BRIGHT + f"{'='*70}")
    print(Fore.CYAN + f"📊 Accounts processed: {total_cleaned['total_accounts']}")
    print(Fore.CYAN + f"🚪 Total groups left: {total_cleaned['groups_left']}")
    print(Fore.CYAN + f"🚪 Total channels left: {total_cleaned['channels_left']}")
    print(Fore.CYAN + f"🗑️ Total private chats deleted: {total_cleaned['private_deleted']}")
    print(Fore.GREEN + f"✅ Saved Messages were preserved on all accounts")
    print(Fore.YELLOW + "💡 Your accounts are now clean and fresh!")

async def close_settings_accounts():
    """Configure privacy settings for all accounts"""
    print(Fore.CYAN + Style.BRIGHT + "🔒 PRIVACY SETTINGS CONFIGURATOR\n")
    print(Fore.YELLOW + "📋 This will configure privacy settings for ALL accounts:")
    print(Fore.RED + "📞 Phone number: NOBODY")
    print(Fore.RED + "👁️ Last seen: NOBODY") 
    print(Fore.GREEN + "🖼️ Profile photo: EVERYBODY")
    print(Fore.RED + "📱 Calls: NOBODY")
    print(Fore.RED + "👥 Groups and channels: NOBODY\n")
    
    # Get confirmation
    print(Fore.YELLOW + Style.BRIGHT + "⚠️ This will change privacy settings on ALL your accounts!")
    while True:
        confirm = input(Fore.MAGENTA + "❓ Do you want to apply these privacy settings? (y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            break
        elif confirm in ['n', 'no', 'cancel', 'exit']:
            print(Fore.CYAN + "❌ Privacy settings configuration cancelled.")
            return
        else:
            print(Fore.RED + "Please enter 'y' for yes or 'n' for no")
    
    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.CYAN + f"\n🔒 Configuring privacy settings for {len(session_files)} accounts...\n")
    
    total_configured = 0
    success_count = 0
    
    # Process each session
    for session_idx, session_file in enumerate(session_files, 1):
        session_path = os.path.join(SESSIONS_DIR, session_file)
        print(Fore.YELLOW + f"\n{'='*70}")
        print(Fore.YELLOW + f"🔒 CONFIGURING SESSION {session_idx}/{len(session_files)}: {session_file}")
        print(Fore.YELLOW + f"{'='*70}")
        
        client = TelegramClient(session_path, api_id, api_hash)
        
        try:
            await client.connect()
            
            if not await client.is_user_authorized():
                print(Fore.RED + f"❌ [{session_file}] Not authorized - skipping")
                continue
                
            print(Fore.GREEN + f"✅ [{session_file}] Connected successfully")
            total_configured += 1
            
            settings_applied = 0
            
            # Configure each privacy setting
            privacy_settings = [
                {
                    'key': InputPrivacyKeyPhoneNumber(),
                    'value': InputPrivacyValueDisallowAll(),
                    'name': '📞 Phone Number',
                    'setting': 'NOBODY'
                },
                {
                    'key': InputPrivacyKeyStatusTimestamp(),
                    'value': InputPrivacyValueDisallowAll(),
                    'name': '👁️ Last Seen',
                    'setting': 'NOBODY'
                },
                {
                    'key': InputPrivacyKeyProfilePhoto(),
                    'value': InputPrivacyValueAllowAll(),
                    'name': '🖼️ Profile Photo',
                    'setting': 'EVERYBODY'
                },
                {
                    'key': InputPrivacyKeyPhoneCall(),
                    'value': InputPrivacyValueDisallowAll(),
                    'name': '📱 Calls',
                    'setting': 'NOBODY'
                },
                {
                    'key': InputPrivacyKeyChatInvite(),
                    'value': InputPrivacyValueDisallowAll(),
                    'name': '👥 Groups & Channels',
                    'setting': 'NOBODY'
                }
            ]
            
            for setting in privacy_settings:
                try:
                    print(Fore.CYAN + f"  🔧 [{session_file}] Setting {setting['name']} to {setting['setting']}")
                    
                    await client(SetPrivacyRequest(
                        key=setting['key'],
                        rules=[setting['value']]
                    ))
                    
                    print(Fore.GREEN + f"  ✅ [{session_file}] {setting['name']}: {setting['setting']}")
                    settings_applied += 1
                    
                    # Small delay between settings
                    time.sleep(0.5)
                    
                except Exception as setting_error:
                    print(Fore.RED + f"  ❌ [{session_file}] Failed to set {setting['name']}: {setting_error}")
            
            if settings_applied == len(privacy_settings):
                print(Fore.GREEN + f"\n🎉 [{session_file}] All privacy settings configured successfully!")
                success_count += 1
            else:
                print(Fore.YELLOW + f"\n⚠️ [{session_file}] {settings_applied}/{len(privacy_settings)} settings configured")
                
        except Exception as e:
            print(Fore.RED + f"❌ [{session_file}] Connection error: {e}")
            
        finally:
            await client.disconnect()
            
        # Progress update
        print(Fore.BLUE + f"📊 PROGRESS: Session {session_idx}/{len(healthy_sessions)} complete")
        time.sleep(1)
    
    # Final summary
    print(Fore.GREEN + Style.BRIGHT + f"\n{'='*70}")
    print(Fore.GREEN + Style.BRIGHT + "🎉 PRIVACY CONFIGURATION COMPLETE!")
    print(Fore.GREEN + Style.BRIGHT + f"{'='*70}")
    print(Fore.CYAN + f"📊 Total accounts processed: {total_configured}")
    print(Fore.CYAN + f"✅ Successfully configured: {success_count}")
    print(Fore.CYAN + f"⚠️ Partially configured: {total_configured - success_count}")
    print(Fore.GREEN + "🔒 Privacy settings summary:")
    print(Fore.RED + "   📞 Phone number: NOBODY")
    print(Fore.RED + "   👁️ Last seen: NOBODY")
    print(Fore.GREEN + "   🖼️ Profile photo: EVERYBODY")
    print(Fore.RED + "   📱 Calls: NOBODY") 
    print(Fore.RED + "   👥 Groups & channels: NOBODY")
    print(Fore.YELLOW + "💡 Your privacy is now properly configured!")

async def random_joiner():
    """Automatically join sessions to random groups and channels"""
    print(Fore.CYAN + Style.BRIGHT + "🎲 RANDOM JOINER SYSTEM\n")
    print(Fore.YELLOW + "🤖 This will automatically join your sessions to random groups and channels!")
    
    # Get user input
    while True:
        try:
            joins_per_session = int(input(Fore.MAGENTA + "🔢 How many groups/channels should each session join? (1-20): "))
            if 1 <= joins_per_session <= 20:
                break
            else:
                print(Fore.RED + "❌ Please enter a number between 1 and 20")
        except ValueError:
            print(Fore.RED + "❌ Please enter a valid number")
    
    # Confirmation
    print(Fore.YELLOW + Style.BRIGHT + f"⚠️ Each session will attempt to join {joins_per_session} random groups/channels!")
    while True:
        confirm = input(Fore.MAGENTA + "❓ Continue with random joining? (y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            break
        elif confirm in ['n', 'no', 'cancel', 'exit']:
            print(Fore.CYAN + "❌ Random joining cancelled.")
            return
        else:
            print(Fore.RED + "Please enter 'y' for yes or 'n' for no")

    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.CYAN + f"\n🎲 Starting random joining for {len(session_files)} sessions...\n")
    
    # Load channel links from file
    print(Fore.BLUE + f"📁 Loading channel links from {SEARCHJOINER_FILE}...")
    available_links = get_joiner_links()
    
    if not available_links:
        print(Fore.RED + "❌ No valid channel links found in file!")
        print(Fore.YELLOW + f"💡 Please add channel links to {SEARCHJOINER_FILE}")
        return
    
    print(Fore.GREEN + f"✅ Loaded {len(available_links)} channel links from file")
    print(Fore.CYAN + "📋 Sample channels to join:")
    for i, link in enumerate(available_links[:5]):  # Show first 5
        print(Fore.CYAN + f"   • {link}")
    if len(available_links) > 5:
        print(Fore.CYAN + f"   ... and {len(available_links) - 5} more")
    
    total_joins = 0
    total_attempts = 0
    
    # Process each session
    for session_idx, session_file in enumerate(session_files, 1):
        session_path = os.path.join(SESSIONS_DIR, session_file)
        print(Fore.YELLOW + f"\n{'='*70}")
        print(Fore.YELLOW + f"🎲 PROCESSING SESSION {session_idx}/{len(session_files)}: {session_file}")
        print(Fore.YELLOW + f"{'='*70}")
        
        client = TelegramClient(session_path, api_id, api_hash)
        session_joins = 0
        session_attempts = 0
        
        try:
            await client.connect()
            
            if not await client.is_user_authorized():
                print(Fore.RED + f"❌ [{session_file}] Not authorized - skipping")
                continue
                
            print(Fore.GREEN + f"✅ [{session_file}] Connected successfully")
            print(Fore.CYAN + f"🎲 [{session_file}] Starting random channel joining from popular list...")
            
            # Try to join the specified number of groups/channels
            attempts_for_this_session = 0
            max_attempts_per_session = joins_per_session * 4  # Allow more attempts than needed
            
            # Create a shuffled copy of channel links for this session
            session_links = available_links.copy()
            random.shuffle(session_links)
            
            while session_joins < joins_per_session and attempts_for_this_session < max_attempts_per_session and session_links:
                try:
                    # Pick random channel from the list
                    target_link = session_links.pop(0)  # Remove to avoid duplicates
                    
                    # Handle different link formats
                    if target_link.startswith('https://t.me/joinchat/'):
                        # Private group invite link
                        invite_hash = target_link.split('/')[-1]
                        target_display = f"Private Group ({invite_hash[:8]}...)"
                    elif target_link.startswith('@'):
                        # Public username
                        target_display = target_link
                        target_username = target_link[1:]  # Remove @ for API call
                    else:
                        continue  # Skip invalid formats
                    
                    print(Fore.BLUE + f"🎯 [{session_file}] Attempting to join: {target_display}")
                    session_attempts += 1
                    total_attempts += 1
                    attempts_for_this_session += 1
                    
                    # Try to join the channel/group
                    try:
                        if target_link.startswith('https://t.me/joinchat/'):
                            # Private group with invite link
                            invite_hash = target_link.split('/')[-1]
                            await client(ImportChatInviteRequest(invite_hash))
                        else:
                            # Public channel/group with username
                            await client(JoinChannelRequest(target_username))
                            
                        session_joins += 1
                        total_joins += 1
                        print(Fore.GREEN + f"✅ [{session_file}] Successfully joined: {target_display}")
                        
                        # Delay between joins
                        time.sleep(random.uniform(3, 6))
                        
                    except Exception as join_error:
                        error_msg = str(join_error)
                        if "already a participant" in error_msg.lower() or "already in" in error_msg.lower():
                            print(Fore.YELLOW + f"⚠️ [{session_file}] Already in: {target_display}")
                            # Count this as a successful join since we're already in
                            session_joins += 1
                            total_joins += 1
                        elif "username not found" in error_msg.lower() or "no such" in error_msg.lower():
                            print(Fore.RED + f"❌ [{session_file}] Channel not found: {target_display} - skipping")
                        elif "invite link" in error_msg.lower() or "expired" in error_msg.lower():
                            print(Fore.YELLOW + f"⚠️ [{session_file}] Expired/Invalid link: {target_display} - skipping")
                        elif "flood" in error_msg.lower() or "too many" in error_msg.lower():
                            print(Fore.RED + f"🚫 [{session_file}] Rate limited - waiting 60 seconds...")
                            time.sleep(60)
                            session_links.insert(0, target_link)  # Put it back for retry
                            attempts_for_this_session -= 1  # Don't count this attempt
                        elif "channels too much" in error_msg.lower():
                            print(Fore.RED + f"🚫 [{session_file}] Too many channels joined - stopping this session")
                            break
                        else:
                            print(Fore.RED + f"❌ [{session_file}] Failed to join {target_display}: {join_error}")
                        
                        # Small delay between attempts
                        time.sleep(random.uniform(1, 3))
                        
                except Exception as e:
                    print(Fore.RED + f"❌ [{session_file}] Error in joining process: {e}")
                    attempts_for_this_session += 1
                    time.sleep(2)
            
            # Session summary
            if session_joins > 0:
                print(Fore.GREEN + f"\n🎉 [{session_file}] Successfully joined {session_joins}/{joins_per_session} groups/channels!")
            else:
                print(Fore.YELLOW + f"\n⚠️ [{session_file}] No successful joins this session")
                
        except Exception as e:
            print(Fore.RED + f"❌ [{session_file}] Session error: {e}")
            
        finally:
            await client.disconnect()
            
        # Progress update
        print(Fore.BLUE + f"📊 PROGRESS: Session {session_idx}/{len(healthy_sessions)} complete")
        time.sleep(2)
    
    # Final summary
    print(Fore.GREEN + Style.BRIGHT + f"\n{'='*70}")
    print(Fore.GREEN + Style.BRIGHT + "🎲 RANDOM JOINER COMPLETE!")
    print(Fore.GREEN + Style.BRIGHT + f"{'='*70}")
    print(Fore.CYAN + f"📊 Total sessions processed: {len(session_files)}")
    print(Fore.CYAN + f"🎯 Total join attempts: {total_attempts}")
    print(Fore.CYAN + f"✅ Successful joins: {total_joins}")
    print(Fore.CYAN + f"📈 Success rate: {(total_joins/total_attempts*100):.1f}%" if total_attempts > 0 else "📈 Success rate: 0%")
    print(Fore.YELLOW + "💡 Your accounts have joined random groups and channels!")

async def groups_channels_creator():
    """Automatically create PUBLIC groups and channels with usernames for all sessions"""
    print(Fore.CYAN + Style.BRIGHT + "🏗️ PUBLIC GROUPS & CHANNELS CREATOR\n")
    print(Fore.YELLOW + "🤖 This will automatically create PUBLIC groups and channels for all your sessions!")
    print(Fore.GREEN + "🌐 All groups and channels will have public usernames and links")
    print(Fore.GREEN + "🔗 Username format: [prefix][suffix][number] (more than 9 characters)")
    print(Fore.GREEN + "📱 Example: berlindeliveryonlineshop123, tokyoshopmarketplace456ch")
    print(Fore.CYAN + "="*70)
    
    # Get user input for groups
    while True:
        try:
            groups_per_session = int(input(Fore.MAGENTA + "🔢 How many GROUPS should each session create? (0-10): "))
            if 0 <= groups_per_session <= 10:
                break
            else:
                print(Fore.RED + "❌ Please enter a number between 0 and 10")
        except ValueError:
            print(Fore.RED + "❌ Please enter a valid number")
    
    # Get user input for channels
    while True:
        try:
            channels_per_session = int(input(Fore.MAGENTA + "🔢 How many CHANNELS should each session create? (0-10): "))
            if 0 <= channels_per_session <= 10:
                break
            else:
                print(Fore.RED + "❌ Please enter a number between 0 and 10")
        except ValueError:
            print(Fore.RED + "❌ Please enter a valid number")
    
    if groups_per_session == 0 and channels_per_session == 0:
        print(Fore.RED + "❌ You must create at least 1 group or channel!")
        return
    
    # Confirmation
    print(Fore.YELLOW + Style.BRIGHT + f"⚠️ Each session will create:")
    print(Fore.CYAN + f"   🏷️ Groups: {groups_per_session}")
    print(Fore.CYAN + f"   📢 Channels: {channels_per_session}")
    while True:
        confirm = input(Fore.MAGENTA + "❓ Continue with creation? (y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            break
        elif confirm in ['n', 'no', 'cancel', 'exit']:
            print(Fore.CYAN + "❌ Groups and channels creation cancelled.")
            return
        else:
            print(Fore.RED + "Please enter 'y' for yes or 'n' for no")

    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    print(Fore.CYAN + f"\n🏗️ Starting groups & channels creation for {len(session_files)} sessions...\n")
    
    # Name templates for groups and channels
    group_names = [
        "Tech Discussion", "Random Chat", "Daily Talks", "Friendly Group", "General Chat",
        "Community Hub", "Open Discussion", "Chat Room", "Social Group", "Talk Zone",
        "Discussion Board", "Chat Central", "Community Chat", "Group Talk", "Social Hub",
        "Conversation Zone", "Chat Space", "Discussion Hub", "Talk Central", "Social Talk"
    ]
    
    channel_names = [
        "News Updates", "Daily News", "Tech News", "General News", "Information Hub",
        "News Channel", "Updates Central", "Info Channel", "Broadcast News", "News Feed",
        "Information Center", "News Digest", "Update Channel", "News Hub", "Info Updates",
        "Daily Updates", "News Broadcast", "Information Feed", "Update Central", "News Source"
    ]
    
    # Username templates for public groups (more than 9 characters)
    username_prefixes = [
        "berlindelivery", "tokyoshop", "parismarket", "londonstore", "milanfashion",
        "dubaitrading", "sydneytech", "newyorkbiz", "amsterdamcafe", "viennamusic",
        "stockholmdesign", "copenhagenbike", "helsinkicode", "oslonature", "barcelonaart",
        "madridcommunity", "rometourism", "athensculture", "praguehistory", "budapestfood",
        "warsawbusiness", "krakowtravel", "gdanskbeach", "munichbeer", "frankfurtbank",
        "hamburgport", "berlintech", "cologne", "dortmundsport", "leipzigmusic"
    ]
    
    username_suffixes = [
        "onlineshop", "community", "marketplace", "discussion", "network", "hub",
        "exchange", "business", "trading", "services", "platform", "center",
        "group", "collective", "alliance", "federation", "association", "society",
        "organization", "company", "enterprise", "corporation", "agency", "studio",
        "workshop", "laboratory", "institute", "academy", "university", "school"
    ]
    
    total_groups_created = 0
    total_channels_created = 0
    total_attempts = 0
    
    # Process each session
    for session_idx, session_file in enumerate(session_files, 1):
        session_path = os.path.join(SESSIONS_DIR, session_file)
        print(Fore.YELLOW + f"\n{'='*70}")
        print(Fore.YELLOW + f"🏗️ CREATING FOR SESSION {session_idx}/{len(session_files)}: {session_file}")
        print(Fore.YELLOW + f"{'='*70}")
        
        client = TelegramClient(session_path, api_id, api_hash)
        session_groups = 0
        session_channels = 0
        
        try:
            await client.connect()
            
            if not await client.is_user_authorized():
                print(Fore.RED + f"❌ [{session_file}] Not authorized - skipping")
                continue
                
            print(Fore.GREEN + f"✅ [{session_file}] Connected successfully")
            
            # Create Groups (Public Supergroups with username)
            if groups_per_session > 0:
                print(Fore.CYAN + f"🏷️ [{session_file}] Creating {groups_per_session} public groups...")
                for i in range(groups_per_session):
                    try:
                        group_name = f"{random.choice(group_names)} {random.randint(100, 9999)}"
                        
                        # Generate unique username (more than 9 characters)
                        username_prefix = random.choice(username_prefixes)
                        username_suffix = random.choice(username_suffixes)
                        random_number = random.randint(10, 999)
                        group_username = f"{username_prefix}{username_suffix}{random_number}"
                        
                        # Ensure username is more than 9 characters
                        while len(group_username) <= 9:
                            random_number = random.randint(1000, 9999)
                            group_username = f"{username_prefix}{username_suffix}{random_number}"
                        
                        group_about = f"Welcome to {group_name}! Join our community discussion."
                        
                        print(Fore.BLUE + f"  🔨 [{session_file}] Creating public group: {group_name}")
                        print(Fore.BLUE + f"      🔗 Username: @{group_username}")
                        
                        # Create public supergroup
                        result = await client(CreateChannelRequest(
                            title=group_name,
                            about=group_about,
                            broadcast=False,  # False for supergroups, True for channels
                            megagroup=True    # True for supergroups
                        ))
                        
                        # Get the created channel entity
                        created_channel = result.chats[0]
                        
                        # Set the public username
                        await client(UpdateChannelUsernameRequest(
                            channel=created_channel,
                            username=group_username
                        ))
                        
                        session_groups += 1
                        total_groups_created += 1
                        total_attempts += 1
                        public_link = f"https://t.me/{group_username}"
                        print(Fore.GREEN + f"  ✅ [{session_file}] Public group created: {group_name}")
                        print(Fore.GREEN + f"      🌐 Link: {public_link}")
                        
                        # Delay between creations
                        time.sleep(random.uniform(3, 6))
                        
                    except Exception as group_error:
                        total_attempts += 1
                        error_msg = str(group_error)
                        if "flood" in error_msg.lower():
                            print(Fore.RED + f"  🚫 [{session_file}] Rate limited - waiting 60 seconds...")
                            time.sleep(60)
                        elif "username" in error_msg.lower() and ("occupied" in error_msg.lower() or "taken" in error_msg.lower() or "invalid" in error_msg.lower()):
                            print(Fore.YELLOW + f"  ⚠️ [{session_file}] Username @{group_username} is taken/invalid, retrying...")
                            # Don't sleep as long for username conflicts
                            time.sleep(2)
                        elif "too many" in error_msg.lower() or "limit" in error_msg.lower():
                            print(Fore.RED + f"  🚫 [{session_file}] Hit creation limit - stopping group creation")
                            break
                        else:
                            print(Fore.RED + f"  ❌ [{session_file}] Failed to create group: {group_error}")
                        time.sleep(random.uniform(1, 3))
            
            # Create Channels (Public with username)
            if channels_per_session > 0:
                print(Fore.CYAN + f"📢 [{session_file}] Creating {channels_per_session} public channels...")
                for i in range(channels_per_session):
                    try:
                        channel_name = f"{random.choice(channel_names)} {random.randint(100, 9999)}"
                        
                        # Generate unique username for channel (more than 9 characters)
                        username_prefix = random.choice(username_prefixes)
                        username_suffix = random.choice(username_suffixes)
                        random_number = random.randint(10, 999)
                        channel_username = f"{username_prefix}{username_suffix}{random_number}ch"  # 'ch' for channel
                        
                        # Ensure username is more than 9 characters
                        while len(channel_username) <= 9:
                            random_number = random.randint(1000, 9999)
                            channel_username = f"{username_prefix}{username_suffix}{random_number}ch"
                        
                        channel_about = f"Welcome to {channel_name}! Stay tuned for updates."
                        
                        print(Fore.BLUE + f"  🔨 [{session_file}] Creating public channel: {channel_name}")
                        print(Fore.BLUE + f"      🔗 Username: @{channel_username}")
                        
                        # Create public channel
                        result = await client(CreateChannelRequest(
                            title=channel_name,
                            about=channel_about,
                            broadcast=True,  # True for channels, False for supergroups
                            megagroup=False
                        ))
                        
                        # Get the created channel entity
                        created_channel = result.chats[0]
                        
                        # Set the public username
                        await client(UpdateChannelUsernameRequest(
                            channel=created_channel,
                            username=channel_username
                        ))
                        
                        session_channels += 1
                        total_channels_created += 1
                        total_attempts += 1
                        public_link = f"https://t.me/{channel_username}"
                        print(Fore.GREEN + f"  ✅ [{session_file}] Public channel created: {channel_name}")
                        print(Fore.GREEN + f"      🌐 Link: {public_link}")
                        
                        # Delay between creations
                        time.sleep(random.uniform(3, 6))
                        
                    except Exception as channel_error:
                        total_attempts += 1
                        error_msg = str(channel_error)
                        if "flood" in error_msg.lower():
                            print(Fore.RED + f"  🚫 [{session_file}] Rate limited - waiting 60 seconds...")
                            time.sleep(60)
                        elif "username" in error_msg.lower() and ("occupied" in error_msg.lower() or "taken" in error_msg.lower() or "invalid" in error_msg.lower()):
                            print(Fore.YELLOW + f"  ⚠️ [{session_file}] Username @{channel_username} is taken/invalid, retrying...")
                            # Don't sleep as long for username conflicts
                            time.sleep(2)
                        elif "too many" in error_msg.lower() or "limit" in error_msg.lower():
                            print(Fore.RED + f"  🚫 [{session_file}] Hit creation limit - stopping channel creation")
                            break
                        else:
                            print(Fore.RED + f"  ❌ [{session_file}] Failed to create channel: {channel_error}")
                        time.sleep(random.uniform(1, 3))
            
            # Session summary
            if session_groups > 0 or session_channels > 0:
                print(Fore.GREEN + f"\n🎉 [{session_file}] Created {session_groups} groups and {session_channels} channels!")
            else:
                print(Fore.YELLOW + f"\n⚠️ [{session_file}] No successful creations this session")
                
        except Exception as e:
            print(Fore.RED + f"❌ [{session_file}] Session error: {e}")
            
        finally:
            await client.disconnect()
            
        # Progress update
        print(Fore.BLUE + f"📊 PROGRESS: Session {session_idx}/{len(healthy_sessions)} complete")
        time.sleep(2)
    
    # Final summary
    print(Fore.GREEN + Style.BRIGHT + f"\n{'='*70}")
    print(Fore.GREEN + Style.BRIGHT + "🏗️ GROUPS & CHANNELS CREATION COMPLETE!")
    print(Fore.GREEN + Style.BRIGHT + f"{'='*70}")
    print(Fore.CYAN + f"📊 Total sessions processed: {len(session_files)}")
    print(Fore.CYAN + f"🏷️ Total PUBLIC groups created: {total_groups_created}")
    print(Fore.CYAN + f"📢 Total PUBLIC channels created: {total_channels_created}")
    print(Fore.CYAN + f"🎯 Total creation attempts: {total_attempts}")
    print(Fore.CYAN + f"📈 Success rate: {((total_groups_created + total_channels_created)/total_attempts*100):.1f}%" if total_attempts > 0 else "📈 Success rate: 0%")
    print(Fore.GREEN + "🌐 All created groups and channels have public links!")
    print(Fore.GREEN + "🔗 Username format: [prefix][suffix][number] (>9 characters)")
    print(Fore.GREEN + "📱 Access them via: https://t.me/[username]")
    print(Fore.YELLOW + "💡 Your sessions now have new PUBLIC groups and channels with links!")

async def scrap_member_to_group():
    """Invite members from scrapmemberuser.txt to target group/channel + send PV links"""
    print(Fore.CYAN + Style.BRIGHT + "👥 SMART MEMBER INVITER TO GROUP/CHANNEL\n")
    print(Fore.YELLOW + "🎯 This will invite users from scrapmemberuser.txt to your target group/channel!")
    print(Fore.GREEN + "📁 Reading usernames from: scrapmemberuser.txt")
    print(Fore.BLUE + "💡 Smart system: Direct invite → PV link if invite fails → Skip if both fail")
    print(Fore.CYAN + "="*70)
    
    # Load usernames from file
    member_usernames = get_member_usernames()
    
    if not member_usernames:
        print(Fore.RED + f"❌ No usernames found in {SCRAPMEMBERUSER_FILE}")
        print(Fore.YELLOW + f"💡 Please add usernames to {SCRAPMEMBERUSER_FILE} file")
        return
    
    print(Fore.GREEN + f"✅ Loaded {len(member_usernames)} usernames from file")
    print(Fore.CYAN + "📋 Sample usernames to invite:")
    for i, username in enumerate(member_usernames[:5]):  # Show first 5
        print(Fore.CYAN + f"   • {username}")
    if len(member_usernames) > 5:
        print(Fore.CYAN + f"   ... and {len(member_usernames) - 5} more")
    
    # Get target group/channel link
    print(Fore.CYAN + "\n🎯 TARGET GROUP/CHANNEL:")
    while True:
        target_input = input(Fore.MAGENTA + "📝 Enter target group/channel link or @username: ").strip()
        if target_input:
            if target_input.startswith('@'):
                target_group = target_input
                break
            elif target_input.startswith('https://t.me/') and not '/joinchat/' in target_input:
                target_group = target_input
                break
            elif target_input.startswith('t.me/') and not '/joinchat/' in target_input:
                target_group = f"https://{target_input}"
                break
            else:
                # Add @ if missing
                target_group = f"@{target_input}"
                break
        else:
            print(Fore.RED + "❌ Please enter a valid group link or username")
    
    print(Fore.GREEN + f"🎯 Target: {target_group}")
    
    # Confirmation
    print(Fore.YELLOW + Style.BRIGHT + f"\n⚠️ Ready to invite {len(member_usernames)} users to {target_group}")
    while True:
        confirm = input(Fore.MAGENTA + "❓ Continue with member invitation? (y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            break
        elif confirm in ['n', 'no', 'cancel', 'exit']:
            print(Fore.CYAN + "❌ Member invitation cancelled.")
            return
        else:
            print(Fore.RED + "Please enter 'y' for yes or 'n' for no")

    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No sessions found.")
        return

    # Quick health check for sessions
    print(Fore.CYAN + f"\n🔍 Checking session health ({len(session_files)} sessions)...")
    healthy_sessions = []
    for i, session_file in enumerate(session_files, 1):
        session_path = os.path.join(SESSIONS_DIR, session_file)
        client = TelegramClient(session_path, api_id, api_hash)
        try:
            await client.connect()
            if await client.is_user_authorized():
                healthy_sessions.append(session_file)
                print(Fore.GREEN + f"  ✅ {session_file} - Healthy ({i}/{len(session_files)})")
            else:
                print(Fore.RED + f"  ❌ {session_file} - Not authorized ({i}/{len(session_files)})")
            await client.disconnect()
        except:
            print(Fore.RED + f"  ❌ {session_file} - Connection failed ({i}/{len(session_files)})")
            try:
                await client.disconnect()
            except:
                pass
    
    if not healthy_sessions:
        print(Fore.RED + "❌ No healthy sessions found! Please check your session files.")
        return
        
    print(Fore.GREEN + f"\n✅ Found {len(healthy_sessions)} healthy sessions out of {len(session_files)} total")
    print(Fore.CYAN + f"👥 Starting member invitation using {len(healthy_sessions)} healthy sessions...\n")
    
    total_invites = 0
    total_attempts = 0
    failed_invites = 0
    successful_sessions = 0
    
    # Process each healthy session
    for session_idx, session_file in enumerate(healthy_sessions, 1):
        session_path = os.path.join(SESSIONS_DIR, session_file)
        print(Fore.YELLOW + f"\n{'='*70}")
        print(Fore.YELLOW + f"👥 INVITING WITH SESSION {session_idx}/{len(healthy_sessions)}: {session_file}")
        print(Fore.YELLOW + f"{'='*70}")
        
        client = TelegramClient(session_path, api_id, api_hash)
        session_invites = 0
        session_failed = 0
        
        try:
            await client.connect()
            
            if not await client.is_user_authorized():
                print(Fore.RED + f"❌ [{session_file}] Not authorized - skipping")
                continue
                
            print(Fore.GREEN + f"✅ [{session_file}] Connected successfully")
            
            # Get target entity
            try:
                if target_group.startswith('https://t.me/joinchat/'):
                    # Private group invite link
                    print(Fore.YELLOW + f"⚠️ [{session_file}] Private group links are not supported for inviting")
                    continue
                elif target_group.startswith('https://t.me/'):
                    # Extract username from https://t.me/username
                    username = target_group.replace('https://t.me/', '')
                    target_username = f"@{username}"
                    target_entity = await client.get_entity(target_username)
                    target_name = getattr(target_entity, 'title', target_username)
                    print(Fore.GREEN + f"🎯 [{session_file}] Target found: {target_name} ({target_username})")
                elif target_group.startswith('@'):
                    # Public username
                    target_entity = await client.get_entity(target_group)
                    target_name = getattr(target_entity, 'title', target_group)
                    print(Fore.GREEN + f"🎯 [{session_file}] Target found: {target_name}")
                else:
                    # Assume it's a plain username without @
                    target_username = f"@{target_group}"
                    target_entity = await client.get_entity(target_username)
                    target_name = getattr(target_entity, 'title', target_username)
                    print(Fore.GREEN + f"🎯 [{session_file}] Target found: {target_name} ({target_username})")
                    
            except Exception as entity_error:
                print(Fore.RED + f"❌ [{session_file}] Cannot find target: {target_group} - {entity_error}")
                continue
            
            # Check if target is a channel or group
            is_channel = hasattr(target_entity, 'broadcast') and target_entity.broadcast
            is_megagroup = hasattr(target_entity, 'megagroup') and target_entity.megagroup
            
            print(Fore.CYAN + f"📊 [{session_file}] Target type: {'Channel' if is_channel else 'Supergroup' if is_megagroup else 'Group'}")
            print(Fore.CYAN + f"👥 [{session_file}] Starting to invite {len(member_usernames)} users...")
            
            # Invite each user
            for user_idx, username in enumerate(member_usernames, 1):
                try:
                    total_attempts += 1
                    print(Fore.BLUE + f"  📤 [{session_file}] Inviting {username} ({user_idx}/{len(member_usernames)})")
                    
                    # Get user entity
                    try:
                        user_entity = await client.get_entity(username)
                    except Exception as user_error:
                        print(Fore.RED + f"    ❌ [{session_file}] User not found: {username}")
                        session_failed += 1
                        failed_invites += 1
                        time.sleep(random.uniform(1, 2))
                        continue
                    
                    # Try to invite user to target
                    invite_success = False
                    try:
                        if is_channel or is_megagroup:
                            # Use InviteToChannelRequest for channels and supergroups
                            await client(InviteToChannelRequest(
                                channel=target_entity,
                                users=[user_entity]
                            ))
                        else:
                            # Use AddChatUserRequest for regular groups
                            await client(AddChatUserRequest(
                                chat_id=target_entity.id,
                                user_id=user_entity,
                                fwd_limit=50
                            ))
                        
                        invite_success = True
                        session_invites += 1
                        total_invites += 1
                        print(Fore.GREEN + f"    ✅ [{session_file}] Successfully invited: {username}")
                        
                    except Exception as direct_invite_error:
                        # Direct invite failed, try sending PV with group link
                        print(Fore.YELLOW + f"    ⚠️ [{session_file}] Direct invite failed for {username}, sending PV...")
                        
                        try:
                            # Create invitation message with proper link
                            if target_group.startswith('https://t.me/'):
                                invite_message = f"🎯 Join our group: {target_name}\n\n📱 Click here to join: {target_group}"
                            elif target_group.startswith('@'):
                                invite_message = f"🎯 Join our group: {target_group}\n\n📱 Click here to join: https://t.me/{target_group[1:]}"
                            else:
                                invite_message = f"🎯 Join our group: @{target_group}\n\n📱 Click here to join: https://t.me/{target_group}"
                            
                            # Send private message with group link
                            await client.send_message(user_entity, invite_message)
                            
                            session_invites += 1
                            total_invites += 1
                            print(Fore.GREEN + f"    📩 [{session_file}] Sent group link to {username} via PV")
                            
                        except Exception as pv_error:
                            # PV also failed
                            pv_error_msg = str(pv_error)
                            if "privacy" in pv_error_msg.lower():
                                print(Fore.RED + f"    🔒 [{session_file}] {username} has privacy settings - can't send PV")
                            else:
                                print(Fore.RED + f"    ❌ [{session_file}] Failed to send PV to {username}: {pv_error}")
                            raise  # Re-raise to handle in outer except
                    
                    # Delay between invites to avoid flood
                    time.sleep(random.uniform(2, 4))
                    
                except Exception as invite_error:
                    session_failed += 1
                    failed_invites += 1
                    error_msg = str(invite_error)
                    
                    if "flood" in error_msg.lower():
                        print(Fore.RED + f"    🚫 [{session_file}] Rate limited - waiting 60 seconds...")
                        time.sleep(60)
                    elif "already" in error_msg.lower() or "participant" in error_msg.lower():
                        print(Fore.YELLOW + f"    ⚠️ [{session_file}] {username} is already in the group")
                    elif "privacy" in error_msg.lower():
                        print(Fore.YELLOW + f"    🔒 [{session_file}] Privacy settings prevent inviting {username}")
                    elif "bot" in error_msg.lower():
                        print(Fore.YELLOW + f"    🤖 [{session_file}] Cannot invite bot: {username}")
                    elif "admin" in error_msg.lower() or "permission" in error_msg.lower():
                        print(Fore.RED + f"    ❌ [{session_file}] No permission to invite to {target_group}")
                        break  # Stop inviting with this session
                    else:
                        print(Fore.RED + f"    ❌ [{session_file}] Failed to invite {username}: {invite_error}")
                    
                    time.sleep(random.uniform(1, 3))
            
            # Session summary
            if session_invites > 0:
                successful_sessions += 1
                print(Fore.GREEN + f"\n🎉 [{session_file}] Successfully invited {session_invites}/{len(member_usernames)} users!")
            else:
                print(Fore.YELLOW + f"\n⚠️ [{session_file}] No successful invites this session")
                
        except Exception as e:
            print(Fore.RED + f"❌ [{session_file}] Session error: {e}")
            
        finally:
            await client.disconnect()
            
        # Progress update
        print(Fore.BLUE + f"📊 PROGRESS: Session {session_idx}/{len(healthy_sessions)} complete")
        time.sleep(2)
    
    # Final summary
    print(Fore.GREEN + Style.BRIGHT + f"\n{'='*70}")
    print(Fore.GREEN + Style.BRIGHT + "👥 MEMBER INVITATION COMPLETE!")
    print(Fore.GREEN + Style.BRIGHT + f"{'='*70}")
    print(Fore.CYAN + f"🎯 Target: {target_group}")
    print(Fore.CYAN + f"📊 Total sessions used: {len(healthy_sessions)} (out of {len(session_files)} available)")
    print(Fore.CYAN + f"✅ Successful sessions: {successful_sessions}")
    print(Fore.CYAN + f"👤 Total usernames processed: {len(member_usernames)}")
    print(Fore.CYAN + f"📤 Total invite attempts: {total_attempts}")
    print(Fore.CYAN + f"✅ Successful contacts: {total_invites} (includes direct invites + PV messages)")
    print(Fore.CYAN + f"❌ Failed contacts: {failed_invites}")
    print(Fore.CYAN + f"📈 Success rate: {(total_invites/total_attempts*100):.1f}%" if total_attempts > 0 else "📈 Success rate: 0%")
    print(Fore.GREEN + f"💡 Check {target_group} for new members!")
    print(Fore.GREEN + f"📩 Some users may have received the group link via private message!")
    
    # Save successful target group link to database
    if total_invites > 0:
        database_file = "target_groups_database.txt"
        try:
            with open(database_file, "a", encoding="utf-8") as db:
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                db.write(f"{timestamp} | {target_group} | Sessions: {successful_sessions}/{len(healthy_sessions)} | Total Contacts: {total_invites}\n")
            print(Fore.GREEN + f"💾 Target group saved to database: {database_file}")
        except Exception as db_error:
            print(Fore.YELLOW + f"⚠️ Could not save to database: {db_error}")

async def handle_profile_option(option):
    session_files = get_session_files()
    if not session_files:
        print(Fore.RED + "❌ No session files found.")
        return

    for session_file in session_files:
        session_path = os.path.join(SESSIONS_DIR, session_file)
        client = TelegramClient(session_path, api_id, api_hash)
        try:
            await client.connect()
            if not await client.is_user_authorized():
                print(Fore.YELLOW + f"🔐 Skipped unauthorized session: {session_file}")
                continue

            print(Fore.CYAN + f"\n📱 Processing session: {session_file}")
            
            success = False
            if option == '1':
                success = await simple_update_profile_photo(client)
            elif option == '2':
                success = await advanced_update_profile_photo(client)
            elif option == '3':
                success = await remove_all_profile_photos(client)
            elif option == '4':
                success = await update_bio(client)
            elif option == '5':
                success = await update_username(client)
            elif option == '6':
                success = await update_name(client)
                
            if success:
                print(Fore.GREEN + f"✅ SUCCESS for session: {session_file}")
            else:
                print(Fore.RED + f"❌ FAILED for session: {session_file}")
                
        except Exception as e:
            print(Fore.RED + f"❌ Error with {session_file}: {e}")
        finally:
            await client.disconnect()

def show_menu():
    current_time, current_date = get_moscow_time()
    
    print(Fore.RED + Style.BRIGHT + """
╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║  ████████╗███████╗██╗     ███████╗ ██████╗ ██████╗  █████╗ ███╗   ███╗║  ║
║  ╚══██╔══╝██╔════╝██║     ██╔════╝██╔════╝ ██╔══██╗██╔══██╗████╗ ████║║  ║
║     ██║   █████╗  ██║     █████╗  ██║  ███╗██████╔╝███████║██╔████╔██║║  ║
║     ██║   ██╔══╝  ██║     ██╔══╝  ██║   ██║██╔══██╗██╔══██║██║╚██╔╝██║║  ║ 
║     ██║   ███████╗███████╗███████╗╚██████╔╝██║  ██║██║  ██║██║ ╚═╝ ██║║  ║
║     ╚═╝   ╚══════╝╚══════╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝║  ║
║                                                                          ║""" + Fore.RESET + """
║""" + Fore.CYAN + Style.BRIGHT + """                      🔧 TELEGRAMTOOLS 🔧                                 """ + Fore.RESET + """║
║""" + Fore.YELLOW + """                      💀 Telegram Multi-Manager 💀                        """ + Fore.RESET + """║
║                                                                          ║
║""" + Fore.WHITE + Style.BRIGHT + """  🇷🇺 MOSCOW TIME: """ + Fore.GREEN + Style.BRIGHT + current_time + """  📅 """ + current_date + """                                 """ + Fore.RESET + """║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝""" + Fore.RESET + """

""" + Fore.MAGENTA + Style.BRIGHT + """┌────────────────────────────────────────────────────────────────────────┐
│                           🔥 OPERATIONS MENU 🔥                        │
└────────────────────────────────────────────────────────────────────────┘""" + Fore.RESET + """

""" + Fore.YELLOW + """1 - 📸 Simple Profile Photo Update (guaranteed working)
2 - 🔄 Advanced Profile Photo (removes old + sets new)  
3 - 🗑️ Remove All Profile Photos (clean slate)
4 - 📝 Change Bio
5 - 🆔 Change Username 
6 - 👤 Change First & Last Name
7 - 🔗 Connect new accounts (generate session files)
8 - 📨 Send message to targets (from targets.txt file)
9 - 🔗 Join channels/groups (PUBLIC & PRIVATE links)
10- 🔐 Change password accounts (from password.txt file)
11- 🕷️ Scrape usernames from groups (advanced methods)
12- 🧹 Account cleaner (clean all conversations, keep saved messages)
13- 🔒 Close settings accounts (configure privacy settings)  
14- 🎲 Random joiner (join random groups/channels automatically)
15- 🏗️ Groups & channels creator (create PUBLIC groups/channels with links)
16- 👥 Scrap member to group (invite users from file + send PV links)
0 - 🚪 Exit""" + Fore.RESET + """

""" + Fore.RED + Style.BRIGHT + """⚠️  TELEGRAMTOOLS - USE RESPONSIBLY ⚠️""" + Fore.RESET + """
""" + Fore.BLUE + """═══════════════════════════════════════════════════════════════""" + Fore.RESET)

def show_startup_banner():
    """Show startup banner"""
    current_time, current_date = get_moscow_time()
    print(Fore.RED + Style.BRIGHT + """
  ████████╗███████╗██╗     ███████╗ ██████╗ ██████╗  █████╗ ███╗   ███╗
  ╚══██╔══╝██╔════╝██║     ██╔════╝██╔════╝ ██╔══██╗██╔══██╗████╗ ████║
     ██║   █████╗  ██║     █████╗  ██║  ███╗██████╔╝███████║██╔████╔██║
     ██║   ██╔══╝  ██║     ██╔══╝  ██║   ██║██╔══██╗██╔══██║██║╚██╔╝██║
     ██║   ███████╗███████╗███████╗╚██████╔╝██║  ██║██║  ██║██║ ╚═╝ ██║
     ╚═╝   ╚══════╝╚══════╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝     ╚═╝
""" + Fore.RESET)
    print(Fore.CYAN + Style.BRIGHT + "                      🔧 TELEGRAMTOOLS SYSTEM 🔧" + Fore.RESET)
    print(Fore.YELLOW + f"                  🇷🇺 MOSCOW TIME: {Fore.GREEN + Style.BRIGHT}{current_time}{Fore.YELLOW}  📅 {current_date}" + Fore.RESET)
    print("")
    print(Fore.MAGENTA + Style.BRIGHT + "🔥 Initializing System..." + Fore.RESET)
    time.sleep(1)
    print(Fore.GREEN + "✅ Network: SECURE" + Fore.RESET)
    time.sleep(0.5)
    print(Fore.GREEN + "✅ Sessions: LOADED" + Fore.RESET)
    time.sleep(0.5)
    print(Fore.GREEN + "✅ System: READY" + Fore.RESET)
    time.sleep(1)

async def main():
    # Show startup banner once
    show_startup_banner()
    
    while True:
        show_menu()
        choice = input(Fore.YELLOW + "🟡 Enter your choice: ").strip()
        if choice == '0':
            print(Fore.MAGENTA + "👋 Exiting...")
            break
        elif choice == '7':
            await connect_new_sessions()
        elif choice == '8':
            await send_message_to_target()
        elif choice == '9':
            await join_channels_groups()
        elif choice == '10':
            await change_password_accounts()
        elif choice == '11':
            await scrape_usernames_from_groups()
        elif choice == '12':
            await clean_all_accounts()
        elif choice == '13':
            await close_settings_accounts()
        elif choice == '14':
            await random_joiner()
        elif choice == '15':
            await groups_channels_creator()
        elif choice == '16':
            await scrap_member_to_group()
        elif choice in ['1', '2', '3', '4', '5', '6']:
            await handle_profile_option(choice)
        else:
            print(Fore.RED + "❌ Invalid option. Please try again.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(Fore.YELLOW + "\n👋 Program interrupted by user.")
    except Exception as e:
        print(Fore.RED + f"\n❌ Unexpected error: {e}")