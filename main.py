from fastapi import FastAPI , Depends , HTTPException
from schemas import Todo as TodoSchema , TodoCreate
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Todo
from database import Base , engine
Base.metadata.create_all(bind = engine)

app = FastAPI()

# dependency for db session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally: 
        db.close()


# / endpoint
@app.get("/")
def index():
    return {"message" : "Api is running.."}        

# post route create TODO
@app.post("/todos",response_model=TodoSchema)
def create(todo: TodoCreate , db: Session = Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

# get all tdos
@app.get("/alltodos" , response_model=list[TodoSchema])
def getAlltodo(db: Session = Depends(get_db)):
    return db.query(Todo).all()

# get single todo
@app.get("/todo/{todo_id}",response_model=TodoSchema)
def get_todo(todo_id:int , db: Session = Depends(get_db)):
        todo =  db.query(Todo).filter(Todo.id == todo_id).first()
        if not todo:
            raise  HTTPException(status_code=404,detail="todo not found")
        else : 
            return todo


# put route updation
@app.put("/todo/{todo_id}", response_model=TodoSchema)
def update_todo(todo_id : int, updated:TodoCreate, db: Session = Depends(get_db)):
        todo = db.query(Todo).filter(Todo.id == todo_id).first()
        if not todo:
            raise  HTTPException(status_code=404,detail="todo not found")
        for key,val in updated.dict().items():
             setattr(todo, key,val)
        db.commit()
        db.refresh(todo)
        return todo  

# delete todo
@app.delete("/todo/{todo_id}")
def del_todo(todo_id: int,  db: Session = Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise  HTTPException(status_code=404,detail="todo not found")
    db.delete(todo)
    db.commit()
    return {"message" : "todo deleted successfully..."}