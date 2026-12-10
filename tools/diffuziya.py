"""Stable Diffusion 1.5 bilan rasm yaratish va har bir qadamni saqlash (2-video: "SI rasmni qanday chizadi").

Model ochiq: stable-diffusion-v1-5 (CreativeML OpenRAIL-M litsenziyasi, natijalarni tijoriy ishlatish mumkin).
Protsessorda ishlaydi (GPU shart emas): 768x432, 25 qadam ~ 2,5 daqiqa.

  # vazifalar ro'yxati (JSON): [{"nom": "irbis-s7", "prompt": "...", "urug": 7, "qadam": 25}, ...]
  python3 tools/diffuziya.py yarat vazifalar.json --chiqish assets/02/diffuziya
  # tanlangan vazifaning har qadamini rasmga aylantirish (animatsiya uchun)
  python3 tools/diffuziya.py kadrlar irbis-s7 --chiqish assets/02/diffuziya

Har vazifa uchun: NOM.png (yakuniy rasm) va NOM.pt (har qadamdagi latentlar, kadrlar uchun).
Model keshi: HF_HOME (sukut: ~/.cache/huggingface).
"""
import argparse
import json
import os
import time

import torch
from diffusers import DPMSolverMultistepScheduler, StableDiffusionPipeline

MODEL = "stable-diffusion-v1-5/stable-diffusion-v1-5"
SALBIY = "blurry, low quality, deformed, distorted, watermark, signature, jpeg artifacts, cropped, out of frame"


def quvur():
    pipe = StableDiffusionPipeline.from_pretrained(MODEL, variant="fp16", torch_dtype=torch.float32,
                                                   safety_checker=None, requires_safety_checker=False)
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True)
    pipe.set_progress_bar_config(disable=True)
    torch.set_num_threads(os.cpu_count() or 4)
    return pipe


def yarat(vazifalar, chiqish):
    pipe = quvur()
    for v in vazifalar:
        png = os.path.join(chiqish, v["nom"] + ".png")
        if os.path.exists(png) and not v.get("qayta"):
            print("bor", v["nom"], flush=True)
            continue
        latentlar = []

        def har_qadam(p, i, t, kw):
            latentlar.append(kw["latents"].detach().clone())
            return kw

        g = torch.Generator().manual_seed(int(v["urug"]))
        t0 = time.time()
        natija = pipe(v["prompt"], negative_prompt=v.get("salbiy", SALBIY), num_inference_steps=v.get("qadam", 25),
                      guidance_scale=v.get("yonaltirish", 7.5), width=v.get("en", 768), height=v.get("boy", 432),
                      generator=g, callback_on_step_end=har_qadam, callback_on_step_end_tensor_inputs=["latents"])
        # 0-kadr: boshlang'ich sof shovqin (shu urug'dan qayta tiklanadi)
        g0 = torch.Generator().manual_seed(int(v["urug"]))
        boshi = torch.randn(latentlar[0].shape, generator=g0) * pipe.scheduler.init_noise_sigma
        natija.images[0].save(png)
        torch.save({"latentlar": [boshi] + latentlar, "vazifa": v}, os.path.join(chiqish, v["nom"] + ".pt"))
        print(f"tayyor {v['nom']} {time.time() - t0:.0f}s", flush=True)


@torch.no_grad()
def kadrlar(nom, chiqish, faqat=None):
    """Har qadamdagi (shovqinli) latentni VAE orqali rasmga aylantiradi: shovqindan rasmgacha bo'lgan haqiqiy yo'l."""
    pipe = quvur()
    d = torch.load(os.path.join(chiqish, nom + ".pt"))
    papka = os.path.join(chiqish, nom + "-qadamlar")
    os.makedirs(papka, exist_ok=True)
    for i, lat in enumerate(d["latentlar"]):
        if faqat is not None and i not in faqat:
            continue
        # Boshlang'ich shovqin juda katta masshtabda: VAE uchun u ham boshqa qadamlar kabi me'yorlanadi
        x = lat / pipe.vae.config.scaling_factor
        if i == 0:
            x = lat / lat.std() / pipe.vae.config.scaling_factor
        img = pipe.vae.decode(x).sample
        img = (img / 2 + 0.5).clamp(0, 1)[0].permute(1, 2, 0).numpy()
        pipe.image_processor.numpy_to_pil(img[None])[0].save(os.path.join(papka, f"{i:03d}.png"))
    print("kadrlar", papka, len(d["latentlar"]), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("buyruq", choices=["yarat", "kadrlar"])
    p.add_argument("manba", help="yarat: vazifalar JSON fayli; kadrlar: vazifa nomi (vergul bilan bir nechta)")
    p.add_argument("--chiqish", required=True)
    p.add_argument("--qadamlar", type=int, nargs="+", help="kadrlar: faqat shu qadamlarni chiqarish (masalan 0)")
    a = p.parse_args()
    os.makedirs(a.chiqish, exist_ok=True)
    if a.buyruq == "yarat":
        v = json.load(open(a.manba, encoding="utf-8"))
        yarat(v["vazifalar"] if isinstance(v, dict) else v, a.chiqish)   # ro'yxat yoki {"vazifalar": [...]}
    else:
        for nom in a.manba.split(","):
            kadrlar(nom, a.chiqish, set(a.qadamlar) if a.qadamlar else None)
