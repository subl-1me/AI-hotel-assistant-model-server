from faker import Faker
import random
import json
from datetime import datetime, timedelta

# Main list of common phrases for searching reservations, check-in, and check-out, including various combinations of placeholders.
common_phrases = [
    # Search by name
    "Tengo una reservación a nombre de [name]",
    "Reservación a nombre de [name]",
    "Busco reservación de [name]",
    "Reservación de [name]",
    "Soy [name], tengo reservación",
    "Hola, tengo una reservación a nombre de [name]",
    "Busco reservación a nombre de [name]",
    "¿Hay una reservación a nombre de [name]?",
    "¿Pueden ayudarme a encontrar la reservación de [name]?",
    "Hola, reservé a nombre de [name]",
    "Reservé habitación a nombre de [name]",
    "Mi nombre es [name] y tengo una reservación",

    # Search by confirmation number
    "Necesito confirmar mi reservación con número #[confirmation_number]",
    "Reservación con número #[confirmation_number]",
    "Reservación #[confirmation_number]",
    "Número de confirmación #[confirmation_number]",
    "Tengo confirmación #[confirmation_number]",
    "Confirmación #[confirmation_number], a nombre de [name]",
    "Mi número de reservación es #[confirmation_number]",
    "Reservé con el número #[confirmation_number]",

    # General inquiries
    "Quiero confirmar mi reservación a nombre de [name]",
    "Quiero buscar mi reservación a nombre de [name]",
    "Quiero saber si tengo reservación a nombre de [name]",
    "Quiero hacer check-in a nombre de [name]",
    "Necesito saber si tengo reservación a nombre de [name]",
    "Quisiera revisar mi reservación",

    # Includes type of room
    "Tengo una reservación de habitación [room_type] a nombre de [name]",
    "Reservé una [room_type] para [name]",
    "Busco una reservación para una habitación [room_type]",
    "La reservación es para una habitación [room_type]",

    # Includes check-in and check-out dates
    "Mi reservación es para el [check_in_date]",
    "Reservación a nombre de [name] para el [check_in_date]",
    "Tengo una reservación el día [check_in_date]",
    "Reservé habitación para el [check_in_date]",
    "Estoy registrado para el [check_in_date]",
    "La fecha de entrada es el [check_in_date]",

    # mixed examples
    "Tengo reservación para una habitación [room_type] el [check_in_date]",
    "Reservé una habitación [room_type] para el [check_in_date] a nombre de [name]",
    "Quiero confirmar mi reservación #[confirmation_number] para el [check_in_date]",
    "Hola, soy [name] y tengo reservación #[confirmation_number] para una [room_type] el [check_in_date]",
    "Hola, soy [name] y tengo reservación #[confirmation_number] para una [room_type] el [check_in_date] con salida el [check_out_date]",
]

# Common spanish connectors for reservation management phrases
connectors = [
    'deseo',
    'quiero',
    'me gustaria',
    'necesito',
    'quisiera',
]

# actions
pay_actions = [
    'pagar',
    'confirmar pago',
    'realizar el pago',
    'abonar',
    'liquidar',
    'pago',
]

pay_reservation_common_phrases = [
    "[connector] [pay_actions] [nights] noches",
    "[pay_actions] [nights] noches",
    "[connector] [pay_actions]",
    "[pay_actions]",
    "[connector] [pay_actions] la reservación",
    "[connector] [pay_actions] toda la estancia", 
    "[pay_actions] la reservación",
    "[connector] confirmar [pay_actions]",
    "confirmar [pay_actions]",
    "[connector] [pay_actions] cargos adicionales",
    "[pay_actions] cargos adicionales",
    "[connector] [pay_actions] todas mis noches",
    "[pay_actions] todas mis noches"
]

# Options for number of nights
nights_options = list(map(str, range(1, 11)))

room_types = [
    "sencilla",
    "doble",
    "suite",
] 

# Generate random dates
def random_date(start, end):
    return start + (end - start) * random.random()  

def generate_search_reservation_sentences():
    get_reservation_sentence_List = []
    Faker.seed(0) 
    fake = Faker('es_MX')

    for _ in range(10000):
        guest_name = f"{fake.first_name()} {fake.last_name()}"
        confirmation_number = str(random.randint(10**7, 10**8 - 1))
        room_type = random.choice(room_types)
        check_in_datetime = fake.date_time_between(start_date='-1y', end_date='+1y')
        check_out_datetime = check_in_datetime + timedelta(days=random.randint(1, 7))
        check_in_date = check_in_datetime.strftime("%Y-%m-%d")  
        check_out_date = check_out_datetime.strftime("%Y-%m-%d")  

        replacements = {
            "[name]": {"value": guest_name, "type": "GUEST_NAME"},
            "[confirmation_number]": {"value": confirmation_number, "type": "CONFIRMATION_NUMBER"},
            "[room_type]": {"value": room_type, "type": "ROOM_TYPE"},
            "[check_in_date]": {"value": check_in_date, "type": "CHECK_IN_DATE"},
            "[check_out_date]": {"value": check_out_date, "type": "CHECK_OUT_DATE"},
        }

        template_sentence = random.choice(common_phrases)
        
        # This will store the final sentence and entities
        final_sentence_parts = []
        final_entities = []
        current_offset = 0 

        # Iterate through the template to find placeholders and build the sentence
        i = 0
        while i < len(template_sentence):
            found_placeholder = False
            for placeholder, data in replacements.items():
                if template_sentence[i:].startswith(placeholder):

                    final_sentence_parts.append(data["value"])

                    start_char = current_offset
                    end_char = current_offset + len(data["value"])
                    final_entities.append([start_char, end_char, data["type"]])

                    current_offset += len(data["value"])

                    i += len(placeholder)
                    found_placeholder = True
                    break 
            
            if not found_placeholder:
                final_sentence_parts.append(template_sentence[i])
                current_offset += 1
                i += 1
        
        final_sentence = "".join(final_sentence_parts)

        get_reservation_sentence_List.append({
            "text": final_sentence,
            "entities": final_entities,
            "intent": "SEARCH_RESERVATION",
        })

    return get_reservation_sentence_List

def generate_pay_reservation_sentences():
    pay_phrases = []
    for _ in range(5000):
        connector = random.choice(connectors)
        nights = random.choice(nights_options)
        template_sentence = random.choice(pay_reservation_common_phrases)
        sentence = template_sentence.replace("[connector]", connector).replace("[nights]", nights).replace("[pay_actions]", random.choice(pay_actions))
        
        final_sentence_parts = []
        final_entities = []
        current_offset = 0 
        i = 0
        while i < len(sentence):
            if sentence[i:i+len(nights)] == nights:
                final_sentence_parts.append(nights)
                start_char = current_offset
                end_char = current_offset + len(nights)
                final_entities.append([start_char, end_char, "NIGHTS"])
                current_offset += len(nights)
                i += len(nights)
            else:
                final_sentence_parts.append(sentence[i])
                current_offset += 1
                i += 1
        final_sentence = "".join(final_sentence_parts)
        pay_phrases.append({
            "text": final_sentence,
            "entities": final_entities,
            "intent": "PAY_RESERVATION",
        })
    return pay_phrases



def save_to_file(data, filename):
    with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

mock = generate_search_reservation_sentences()
save_to_file(mock, "./data/train.json")

# Generate and concatenate on ./data/train.json
pay_phrases = generate_pay_reservation_sentences()
with open("./data/train.json", 'r', encoding='utf-8') as f:
    existing_data = json.load(f)
for phrase in pay_phrases:
    existing_data.append(phrase)
save_to_file(existing_data, "./data/train.json")    





