import sys
import ctypes
import subprocess
import os
import glob
import xml.etree.ElementTree as ET

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_winsat():
    print("Running Windows System Assessment Tool (formal)... This may take a few minutes.")
    try:
        # Run winsat formal. 
        # Note: winsat generates XML files in C:\Windows\Performance\WinSAT\DataStore
        subprocess.run(["winsat", "formal"], check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running winsat: {e}")
        return False
    except FileNotFoundError:
        print("winsat command not found.")
        return False

def get_latest_winsat_xml():
    # The default location for WinSAT data
    datastore_path = r"C:\Windows\Performance\WinSAT\DataStore"
    search_pattern = os.path.join(datastore_path, "*.xml")
    
    files = glob.glob(search_pattern)
    if not files:
        return None
    
    # Get the most recent file based on modification time
    latest_file = max(files, key=os.path.getmtime)
    return latest_file

def parse_and_display_results(xml_path):
    print(f"\nParsing results from: {xml_path}")
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        # WinSAT XML structure usually has a <WinSPR> tag containing the scores
        winspr = root.find('.//WinSPR')
        
        if winspr is not None:
            print("\n" + "="*30)
            print("Windows Experience Index Results")
            print("="*30)
            
            scores = {
                "SystemScore": "Base Score",
                "MemoryScore": "Memory (RAM)",
                "CpuScore": "Processor",
                "GraphicsScore": "Graphics",
                "GamingScore": "Gaming Graphics",
                "DiskScore": "Primary Hard Disk"
            }
            
            for tag, label in scores.items():
                element = winspr.find(tag)
                if element is not None:
                    print(f"{label:<20}: {element.text}")
                else:
                    print(f"{label:<20}: N/A")
            print("="*30 + "\n")
        else:
            print("Could not find WinSPR data in the XML file.")
            
    except Exception as e:
        print(f"Error parsing XML: {e}")

def main():
    if is_admin():
        if run_winsat():
            latest_xml = get_latest_winsat_xml()
            if latest_xml:
                parse_and_display_results(latest_xml)
            else:
                print("No WinSAT data files found.")
        
        input("Press Enter to exit...")
    else:
        # Re-run the program with admin rights
        print("Requesting administrator privileges...")
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, " ".join(sys.argv), None, 1
            )
        except Exception as e:
            print(f"Failed to elevate privileges: {e}")
            input("Press Enter to exit...")

if __name__ == "__main__":
    main()