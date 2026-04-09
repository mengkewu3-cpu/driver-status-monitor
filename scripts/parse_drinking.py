"""
Parse DMD distraction JSON files to find Drinking-related annotations.
Output results to a text file.
"""
import json, sys, os

json_files = [
    r"E:\GraduationProject\dmd_data\dmd\gA\1\s1\gA_1_s1_2019-03-08T09;31;15+01;00_rgb_ann_distraction.json",
    r"E:\GraduationProject\dmd_data\dmd\gA\1\s2\gA_1_s2_2019-03-08T09;21;03+01;00_rgb_ann_distraction.json",
    r"E:\GraduationProject\dmd_data\dmd\gA\1\s3\gA_1_s3_2019-03-14T14;31;08+01;00_rgb_ann_distraction.json",
    r"E:\GraduationProject\dmd_data\dmd\gA\1\s4\gA_1_s4_2019-03-22T11;49;58+01;00_rgb_ann_distraction.json",
]

output_path = r"E:\GraduationProject\drinking_analysis.txt"

with open(output_path, "w", encoding="utf-8") as out:
    for jf in json_files:
        session = os.path.basename(os.path.dirname(jf))
        out.write(f"\n{'='*60}\n")
        out.write(f"Session: {session}\n")
        out.write(f"File: {os.path.basename(jf)}\n")
        out.write(f"Size: {os.path.getsize(jf):,} bytes\n")
        out.write(f"{'='*60}\n")
        
        with open(jf, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        root = data.get("openlabel", data.get("vcd", data))
        actions = root.get("actions", {})
        
        all_types = set()
        drinking_actions = []
        bottle_actions = []
        
        for aid, ainfo in actions.items():
            atype = ainfo.get("type", "")
            aname = ainfo.get("name", "")
            intervals = ainfo.get("frame_intervals", [])
            all_types.add(atype)
            
            combined = f"{aname} {atype}".lower()
            if "drinking" in combined or "drink" in combined:
                total_frames = sum(
                    iv.get("frame_end", iv.get("end", 0)) - iv.get("frame_start", iv.get("start", 0)) + 1
                    for iv in intervals
                )
                drinking_actions.append({
                    "id": aid, "name": aname, "type": atype,
                    "intervals": intervals, "total_frames": total_frames
                })
            
            if "bottle" in combined:
                total_frames = sum(
                    iv.get("frame_end", iv.get("end", 0)) - iv.get("frame_start", iv.get("start", 0)) + 1
                    for iv in intervals
                )
                bottle_actions.append({
                    "id": aid, "name": aname, "type": atype,
                    "intervals": intervals, "total_frames": total_frames
                })
        
        out.write(f"\nAll action types ({len(all_types)}):\n")
        for t in sorted(all_types):
            marker = " *** DRINKING ***" if "drinking" in t.lower() else ""
            marker = marker or (" *** BOTTLE ***" if "bottle" in t.lower() else "")
            out.write(f"  - {t}{marker}\n")
        
        if drinking_actions:
            out.write(f"\nDRINKING actions: {len(drinking_actions)}\n")
            for da in drinking_actions:
                out.write(f"  Action ID: {da['id']}, Type: {da['type']}, Name: {da['name']}\n")
                out.write(f"  Total frames: {da['total_frames']}\n")
                out.write(f"  Frame intervals:\n")
                for iv in da['intervals']:
                    start = iv.get("frame_start", iv.get("start", "?"))
                    end = iv.get("frame_end", iv.get("end", "?"))
                    length = int(end) - int(start) + 1
                    out.write(f"    {start} ~ {end} ({length} frames)\n")
        else:
            out.write(f"\nNo drinking actions in {session}\n")
        
        if bottle_actions:
            out.write(f"\nBOTTLE actions: {len(bottle_actions)}\n")
            for ba in bottle_actions:
                out.write(f"  Action ID: {ba['id']}, Type: {ba['type']}, Total frames: {ba['total_frames']}\n")
                for iv in ba['intervals']:
                    start = iv.get("frame_start", iv.get("start", "?"))
                    end = iv.get("frame_end", iv.get("end", "?"))
                    length = int(end) - int(start) + 1
                    out.write(f"    {start} ~ {end} ({length} frames)\n")

print(f"Analysis saved to: {output_path}")
