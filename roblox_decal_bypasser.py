import requests
import base64
import time
import random
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import io

class RobloxDecalBypasser:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Roblox/WinInet',
            'Referer': 'https://www.roblox.com/'
        })
        # Add your .ROBLOSECURITY cookie here
        self.cookie = "_|WARNING:-DO-NOT-SHARE-THIS.--Sharing-this-will-allow-someone-to-log-in-as-you-and-to-steal-your-ROBUX-and-items.|_"
        self.session.cookies.set(".ROBLOSECURITY", self.cookie, domain=".roblox.com")

    def apply_bypass_filters(self, image_path):
        """Apply multiple layers of modifications to bypass Roblox moderation"""
        img = cv2.imread(image_path)
        if img is None:
            print("Failed to load image")
            return None
        
        # Convert to RGB
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        
        # Random noise
        noise = np.random.normal(0, 8, img.shape).astype(np.uint8)
        img = cv2.add(img, noise)
        
        # Slight color shift
        img = cv2.convertScaleAbs(img, alpha=1.05, beta=5)
        
        # Blur + sharpen cycle
        img = cv2.GaussianBlur(img, (3, 3), 0)
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        img = cv2.filter2D(img, -1, kernel)
        
        # Random compression artifacts
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), random.randint(65, 85)]
        _, buffer = cv2.imencode('.jpg', img, encode_param)
        img = cv2.imdecode(buffer, 1)
        
        # Convert back to PIL for final tweaks
        pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        
        # Enhance
        enhancer = ImageEnhance.Contrast(pil_img)
        pil_img = enhancer.enhance(1.15)
        enhancer = ImageEnhance.Brightness(pil_img)
        pil_img = enhancer.enhance(1.08)
        
        # Slight rotation
        pil_img = pil_img.rotate(random.uniform(-0.8, 0.8), expand=False)
        
        output = io.BytesIO()
        pil_img.save(output, format='PNG', quality=95)
        return output.getvalue()

    def upload_decal(self, image_bytes, name="BypassedDecal"):
        """Upload to Roblox with bypass modifications"""
        url = "https://data.roblox.com/data/upload/json"
        
        files = {
            'file': ('decal.png', image_bytes, 'image/png')
        }
        
        data = {
            'name': name,
            'description': 'bypass',
            'assetType': 'Decal'
        }
        
        try:
            response = self.session.post(url, files=files, data=data)
            if response.status_code == 200:
                print("[+] Upload successful")
                print(response.text)
                return response.json()
            else:
                print(f"[-] Status: {response.status_code}")
                print(response.text)
        except Exception as e:
            print(f"Error: {e}")

    def generate_lua_loader(self, decal_id):
        """Generate Lua script to load the bypassed decal"""
        lua = f"""
-- Roblox Decal Bypass Loader
local decalId = {decal_id}

local function applyDecal(part)
    local decal = Instance.new("Decal")
    decal.Texture = "rbxassetid://" .. decalId
    decal.Face = Enum.NormalId.Front
    decal.Parent = part
    print("Bypassed decal applied to " .. part.Name)
end

-- Example usage
for _, v in pairs(workspace:GetDescendants()) do
    if v:IsA("BasePart") then
        applyDecal(v)
    end
end
"""
        with open("decal_bypass_loader.lua", "w") as f:
            f.write(lua)
        print("[+] Generated decal_bypass_loader.lua")

def main():
    bypasser = RobloxDecalBypasser()
    
    image_path = input("Enter path to your image: ").strip()
    
    print("[*] Applying bypass filters...")
    processed_bytes = bypasser.apply_bypass_filters(image_path)
    
    if processed_bytes:
        print("[*] Uploading bypassed decal...")
        result = bypasser.upload_decal(processed_bytes, name="Bypassed_" + str(random.randint(1000,9999)))
        
        if result and 'AssetId' in result:
            decal_id = str(result['AssetId']).split('/')[-1]
            bypasser.generate_lua_loader(decal_id)
        else:
            print("[!] Upload may have been moderated. Try different image or more modifications.")

if __name__ == "__main__":
    main()
