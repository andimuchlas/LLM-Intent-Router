import os
import sys
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import saliency_visualizer

def test():
    print("Initializing model...")
    saliency_visualizer.init_model()
    print("Initializing PCA...")
    saliency_visualizer.init_pca()
    
    test_prompts = [
        "hitung 12 persen dari 1500 dong",
        "buatkan deskripsi kota cyberpunk yang dipenuhi drone",
        "bagaimana menghentikan inflasi bank sentral",
        "review UU PDP indonesia terbaru"
    ]
    
    for prompt in test_prompts:
        print(f"\nAnalyzing: {prompt}")
        try:
            res = saliency_visualizer.analyze_prompt(prompt)
            print("Predictions:")
            for head, val in res["predictions"].items():
                print(f"  {head}: {val['class']} ({val['confidence']:.4f})")
            print("Saliency shapes:")
            for head, scores in res["saliency"].items():
                print(f"  {head}: {len(scores)} scores (sum={sum(scores):.4f})")
            print(f"3D coords: {res['coord_3d']}")
        except Exception as e:
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test()
