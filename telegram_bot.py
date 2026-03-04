#!/usr/bin/env python3
"""
📱 VFS Global Telegram Bot Integration  
Real Telegram bot for VFS appointment notifications
"""

import asyncio
import aiohttp
import json
import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any

logger = logging.getLogger("telegram_bot")

class TelegramBot:
    """Telegram Bot for VFS Notifications"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def initialize(self) -> bool:
        """Initialize Telegram bot session"""
        
        try:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=30)
            )
            
            # Test bot
            result = await self.get_me()
            if result:
                logger.info(f"✅ Telegram bot initialized: @{result.get('username', 'unknown')}")
                return True
            else:
                logger.error("❌ Telegram bot test failed")
                return False
                
        except Exception as e:
            logger.error(f"❌ Telegram bot initialization error: {e}")
            return False
    
    async def get_me(self) -> Optional[Dict]:
        """Get bot information"""
        
        try:
            url = f"{self.base_url}/getMe"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('result')
                else:
                    logger.error(f"Telegram getMe error: {response.status}")
                    return None
                    
        except Exception as e:
            logger.error(f"Telegram getMe exception: {e}")
            return None
    
    async def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """Send message to Telegram"""
        
        try:
            url = f"{self.base_url}/sendMessage"
            
            payload = {
                "chat_id": self.chat_id,
                "text": text,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }
            
            async with self.session.post(url, json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('ok'):
                        logger.info(f"✅ Telegram message sent successfully")
                        return True
                    else:
                        logger.error(f"Telegram API error: {data}")
                        return False
                else:
                    logger.error(f"Telegram HTTP error: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"Telegram send message exception: {e}")
            return False
    
    async def send_appointment_notification(self, appointment_data: Dict[str, Any]) -> bool:
        """Send VFS appointment notification"""
        
        # Format notification message
        message = (
            f"🎉 <b>VFS RANDEVU BULUNDU!</b>\n\n"
            f"📍 <b>Şehir:</b> {appointment_data.get('city', 'N/A')}\n"
            f"📅 <b>Tarih:</b> {appointment_data.get('date', 'N/A')}\n"
            f"⏰ <b>Saat:</b> {appointment_data.get('time', 'N/A')}\n"
            f"📄 <b>Tip:</b> {appointment_data.get('type', 'N/A')}\n\n"
            f"🔗 <b>Rezervasyon linki:</b>\n"
            f"https://visa.vfsglobal.com/tur/en/nld/book-an-appointment\n\n"
            f"⚡ <b>Hızlıca rezervasyon yapın!</b>\n"
            f"📲 <i>Bu bildirim ID:</i> {appointment_data.get('request_id', 'N/A')}"
        )
        
        return await self.send_message(message)
    
    async def send_scan_started_notification(self, city: str, user_email: str, request_id: str) -> bool:
        """Send scan started notification"""
        
        message = (
            f"🎯 <b>VFS Randevu Tarama Başladı</b>\n\n"
            f"📍 <b>Şehir:</b> {city}\n"
            f"📧 <b>Kullanıcı:</b> {user_email}\n"
            f"🆔 <b>Tarama ID:</b> <code>{request_id}</code>\n"
            f"⏰ <b>Başlama:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"🔄 Sistem her 30 saniyede bir randevu kontrol edecek.\n"
            f"📱 Randevu bulunduğunda hemen bildirim alacaksınız!"
        )
        
        return await self.send_message(message)
    
    async def send_error_notification(self, error_message: str, request_id: str) -> bool:
        """Send error notification"""
        
        message = (
            f"❌ <b>VFS Tarama Hatası</b>\n\n"
            f"🆔 <b>Tarama ID:</b> <code>{request_id}</code>\n"
            f"⚠️ <b>Hata:</b> {error_message}\n"
            f"⏰ <b>Zaman:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            f"🔄 Sistem yeniden deneyecek..."
        )
        
        return await self.send_message(message)
    
    async def close(self):
        """Close session"""
        if self.session:
            await self.session.close()
            logger.info("✅ Telegram session closed")

# Test function
async def test_telegram_bot():
    """Test Telegram bot functionality"""
    
    print("📱 Testing Telegram Bot...")
    
    # Test credentials (replace with real ones)
    BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "test_token")
    CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "test_chat")
    
    if BOT_TOKEN == "test_token":
        print("⚠️ Using test credentials - set TELEGRAM_BOT_TOKEN for real test")
        return False
    
    bot = TelegramBot(BOT_TOKEN, CHAT_ID)
    
    try:
        # Initialize bot
        if await bot.initialize():
            print("✅ Bot initialized successfully")
            
            # Test notification
            test_appointment = {
                "city": "Ankara",
                "date": "2026-03-15",
                "time": "14:00",
                "type": "Schengen Visa Application",
                "request_id": "test_123456"
            }
            
            if await bot.send_appointment_notification(test_appointment):
                print("✅ Test notification sent successfully")
                return True
            else:
                print("❌ Test notification failed")
                return False
        else:
            print("❌ Bot initialization failed")
            return False
            
    except Exception as e:
        print(f"❌ Telegram test error: {e}")
        return False
        
    finally:
        await bot.close()

if __name__ == "__main__":
    asyncio.run(test_telegram_bot())