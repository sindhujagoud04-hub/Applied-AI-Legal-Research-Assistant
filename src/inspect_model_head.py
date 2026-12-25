import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

path = "models/meeting_classifier"

tokenizer = AutoTokenizer.from_pretrained(path)
model = AutoModelForSequenceClassification.from_pretrained(path)
model.eval()

print("\nCLASSIFIER BIAS VALUES")
print(model.classifier.bias.detach().numpy())

print("\nCLASSIFIER WEIGHT NORMS")
print(torch.norm(model.classifier.weight, dim=1).detach().numpy())

samples = [
    "The parties have booked a discussion on 20 May 2026 at 4:15 p.m.",
    "I have reserved 24 May 2026 at 11 a.m.",
    "Submit the note by 7 May 2026."
]

for sentence in samples:
    inputs = tokenizer(sentence, return_tensors="pt")

    with torch.no_grad():
        probabilities = model(**inputs).logits.softmax(dim=1)[0]

    print("\nTEXT:", sentence)

    for index, probability in enumerate(probabilities):
        label = model.config.id2label[index]
        print(label, ":", round(probability.item(), 4))