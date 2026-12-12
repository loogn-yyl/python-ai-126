# D039 FastAPI 入门与内存 CRUD

## 三种传参
路径参数 /books/{id}     ← 资源标识
查询参数 /books?author=x  ← 过滤、分页
请求体   POST 的 JSON     ← 复杂结构

## 两类模型
BookIn  进：校验、拒绝
BookOut 出：裁剪、防泄漏

## 五个接口五个动词
GET 列表 200 / GET 单个 404 / POST 201 / PUT 200 / DELETE 204

## Pydantic v2
model_dump() 不是 .dict()
Field(ge=, le=, min_length=, max_length=)

## 422 怎么读
loc 哪个字段 / type 哪种错 / msg 给人看

## 今天的缺陷
数据在内存 list 里，重启就没 → 明天依赖注入，后天 MySQL

## 踩过的坑
1. 中文参数直接拼 URL 会 400，要用 -G --data-urlencode
2. /books/hot 必须写在 /books/{book_id} 前面
