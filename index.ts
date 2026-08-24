import { tool } from '@langchain/core/tools';
import { ChatGroq } from '@langchain/groq';
import { createAgent } from 'langchain';
import { z } from "zod";

const llm = new ChatGroq({
    apiKey: process.env.GROQ_API,
    model: "openai/gpt-oss-20b",
    temperature: 0
});


const manageLight = tool(async ({status}) => {
        const res = await fetch(`http://192.168.0.91/led/${status}`);
        return res.ok;
    },
    {
        name: "manage_light",
        description: "Turns light based on 'on' or 'off' status.",
        schema: z.object({
            status: z.string().describe("Can only be 'on' or 'off'")
        }),
    }
)

const agent = createAgent({
    model: llm,
    tools: [manageLight]
})

const result = await agent.invoke({
  messages: [{ role: "user", content: "its dark here" }],
});

console.log(result.messages.at(-1)?.content);