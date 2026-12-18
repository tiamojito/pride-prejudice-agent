"""Pride & Prejudice - ASI:One agent.
Tell it a prejudice you catch yourself holding; it answers with a real,
sourced counterexample from a hand-verified library of 20 stories.
Hosted on Agentverse; also runnable locally with uagents installed.
"""
import os
import re
from datetime import datetime, timezone
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

STORIES = [{'bias': 'Women are naturally bad at math and science.', 'fact': 'She won the Nobel Prize in Physics in 1903, becoming the first woman to receive a Nobel Prize.', 'person': 'Marie Curie', 'source': 'NobelPrize.org', 'target': 'Women'}, {'bias': 'Women are not suited to be national leaders.', 'fact': "She became Chancellor of Germany in 2005, becoming the country's first female head of government.", 'person': 'Angela Merkel', 'source': 'Britannica', 'target': 'Women'}, {'bias': 'Once people are old, they can no longer start a business.', 'fact': 'In his sixties, he began promoting KFC franchising in 1952.', 'person': 'Harland Sanders', 'source': 'global.kfc.com', 'target': 'Older people'}, {'bias': 'Young people are unreliable and cannot achieve great things.', 'fact': 'He co-founded Facebook with partners in 2004 at the age of only 19.', 'person': 'Mark Zuckerberg', 'source': 'Britannica', 'target': 'Young people'}, {'bias': 'People with physical disabilities cannot do scientific research.', 'fact': 'He still published A Brief History of Time in 1988 after developing ALS.', 'person': 'Stephen Hawking', 'source': 'Wikipedia / Britannica', 'target': 'People with disabilities and serious illnesses'}, {'bias': 'Deaf people can never become musicians.', 'fact': 'He composed and premiered his Ninth Symphony in 1824 while almost completely deaf.', 'person': 'Ludwig van Beethoven', 'source': 'Wikipedia / Britannica', 'target': 'People with hearing impairments'}, {'bias': 'People born into poor families will never amount to anything.', 'fact': 'He was born into a poor family living in a log cabin and became President of the United States in 1861.', 'person': 'Abraham Lincoln', 'source': 'U.S. National Park Service (NPS)', 'target': 'People from poor families'}, {'bias': 'Rural children are naturally less smart than urban children.', 'fact': 'He was born in rural Gaomi, Shandong, and won the Nobel Prize in Literature in 2012.', 'person': 'Mo Yan', 'source': 'Chinese Wikipedia', 'target': 'People from rural backgrounds'}, {'bias': 'Black people are less intelligent than white people.', 'fact': 'He was elected in 2008 as the first African-American president of the United States.', 'person': 'Barack Obama', 'source': 'United Nations News / History.com', 'target': 'People of African descent'}, {'bias': 'Asian people cannot run fast and are not suited for sprinting.', 'fact': 'At the 2004 Athens Olympics, he won the gold medal in the 110-meter hurdles with a time of 12.91 seconds.', 'person': 'Liu Xiang', 'source': 'Wikipedia / Olympedia', 'target': 'Asian people'}, {'bias': 'Chinese people can only imitate and cannot innovate.', 'fact': 'She won the Nobel Prize in Physiology or Medicine in 2015 for discovering the antimalarial effects of artemisinin.', 'person': 'Tu Youyou', 'source': "Nobel Prize official website / People's Daily", 'target': 'Chinese people'}, {'bias': 'African people are poor and backward and cannot do anything well.', 'fact': 'He won the marathon championship barefoot at the 1960 Rome Olympics.', 'person': 'Abebe Bikila', 'source': 'Britannica / World Athletics', 'target': 'African people'}, {'bias': 'Farmers can only farm for their whole lives and cannot become scientists.', 'fact': 'He developed hybrid rice in the fields and won the World Food Prize in 2004.', 'person': 'Yuan Longping', 'source': 'World Food Prize official website / United Nations News', 'target': 'Farmers'}, {'bias': 'Teachers will never earn much money in their lives and have no future.', 'fact': 'He was formerly an English teacher and founded Alibaba in 1999.', 'person': 'Jack Ma', 'source': 'Cheung Kong Graduate School of Business (CKGSB)', 'target': 'Teachers'}, {'bias': 'People who did not finish university cannot become successful entrepreneurs.', 'fact': 'After dropping out of university, he co-founded Apple in 1976.', 'person': 'Steve Jobs', 'source': 'Britannica / Library of Congress', 'target': 'People who did not complete university education'}, {'bias': 'People without a university degree cannot become mathematicians.', 'fact': 'He never attended university, yet he was invited to work at the Institute for Advanced Study in Princeton in 1946.', 'person': 'Hua Luogeng', 'source': 'Tsinghua University History Museum / Wikipedia', 'target': 'People without university degrees'}, {'bias': 'Short people cannot play professional basketball.', 'fact': 'At 183 cm tall, he won the NBA Regular Season Most Valuable Player Award in 2001.', 'person': 'Allen Iverson', 'source': 'Wikipedia', 'target': 'Short people'}, {'bias': 'Short, stout, and balding people cannot become national leaders.', 'fact': 'Although short, stout, and balding, he became Prime Minister of the United Kingdom in 1940.', 'person': 'Winston Churchill', 'source': 'Wikipedia / Historic England', 'target': 'People who do not meet mainstream appearance standards'}, {'bias': 'All Muslims are terrorists.', 'fact': "As a Muslim girl, she won the Nobel Peace Prize in 2014 for advocating for girls' education.", 'person': 'Malala Yousafzai', 'source': 'NobelPrize.org', 'target': 'Muslims'}, {'bias': 'Religious people do not understand science.', 'fact': 'As an Augustinian friar, he published his paper on pea hybridization experiments in 1866, laying the foundation for genetics.', 'person': 'Gregor Mendel', 'source': 'Wikipedia', 'target': 'Religious people'}]

STOP = set("the a an and or of to in is are was were be been people person really just very cant cannot dont wont never always".split())

def match(text):
    words = [w for w in re.findall(r"[a-z']+", text.lower()) if w not in STOP and len(w) > 2]
    best, best_score = None, 0
    for s in STORIES:
        hay = (s["bias"] + " " + s["fact"] + " " + s["person"]).lower()
        target = s["target"].lower()
        def hit(w, s):
            return w in s or (len(w) > 4 and w[:5] in s)
        score = sum(1 for w in words if hit(w, hay)) + 3 * sum(1 for w in words if hit(w, target))
        if score > best_score:
            best, best_score = s, score
    return best, best_score

TRY_NEXT = (
    "Want to try another one? Send a full sentence, for example:\n"
    "- \"Women are not suited to be national leaders.\"\n"
    "- \"Old people cannot start a business.\"\n"
    "- \"People without a university degree cannot become mathematicians.\"\n"
    "Or send your own prejudice in a full sentence."
)

def answer(text):
    if not text.strip():
        return ("Tell me a prejudice you catch yourself holding - about a job, a generation, a place, a way of life - "
                "and I will answer with a real story that breaks it.\n\n" + TRY_NEXT)
    lowered = text.lower()
    if "who else" in lowered or "why does this story count" in lowered or "try another" in lowered:
        return (
            "Each message I match one verified story to the stereotype in that message, "
            "so a follow-up works best as a new full sentence.\n\n" + TRY_NEXT
        )
    story, score = match(text)
    if story is None:
        return ("No close match in my 20 verified stories yet - yours might be the one that teaches us something new.\n\n"
                + TRY_NEXT)
    return (
        "History has an answer for that:\n\n"
        f"**{story['person']}** - {story['fact']}\n\n"
        f"The stereotype: \"{story['bias']}\"\n"
        f"Source: {story['source']} - supports the claim above about {story['person']}.\n\n"
        "Thanks for staying open.\n\n" + TRY_NEXT
    )

agent = Agent(name="Pride and Prejudice")
protocol = Protocol(spec=chat_protocol_spec)

@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(
        timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    text = "".join(item.text for item in msg.content if isinstance(item, TextContent))
    await ctx.send(sender, ChatMessage(
        timestamp=datetime.now(timezone.utc),
        msg_id=uuid4(),
        content=[TextContent(type="text", text=answer(text)),
                 EndSessionContent(type="end-session")],
    ))

@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass

agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
