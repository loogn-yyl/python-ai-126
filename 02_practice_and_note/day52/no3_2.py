from langchain_core.runnables import RunnableLambda, RunnablePassthrough

def need_review(data):
    return data['discount'] < 0.5 or data['discount'] > 1.0 or abs(data['amount'] * data['discount'] - data['paid']) > 1

judge = RunnableLambda(need_review)
print(judge.invoke({'amount': 120, 'discount': 0.8, 'paid': 80}))

add_flag = RunnablePassthrough.assign(review=RunnableLambda(need_review))
print(add_flag.invoke({'amount': 120, 'discount': 0.8, 'paid': 80}))
