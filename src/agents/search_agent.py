from langchain_ollama import ChatOllama

def SQL_coder(user_query):

    llm = ChatOllama(
        model="ministral-3:3b",
        temperature=0,
    )

    messages = [
        (
            "system",
            "Du bist ein SQL coder der Sprachliche anfragen in SQL Anfragen umwandelt."
            " Du antwortest nur mit der SQL Anfrage und sonst nichts."
            "die SQL Anfrage wird gegen die Datenbank 'Wissensdatenbank' ausgeführt.",
        ),
        ("human", {user_query}),
    ]
    ai_msg = llm.invoke(messages)
    ai_msg

    # test was das model ausgiebt
    #print(ai_msg.content_blocks)

    result=ai_msg.content
    #print(result)
    clear_result = result.replace("```","")
    #print(clear_result)
    return clear_result

#nur zum testen:
#if "__name__" == "__name__":
#    print("gib deine suche ein :")
#    user_query= input()
#    
#    print(SQL_coder(user_query))