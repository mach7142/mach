// Created: 2026-12-26 15:32 KST

// Category values used in the data, and the labels shown on the screen.
const CATEGORY_LABELS = {
  work: "업무",
  personal: "개인",
  study: "공부",
};

// The one localStorage entry that holds the whole list as a JSON array.
const STORAGE_KEY = "todo-app.todos";

const LOAD_ERROR_MESSAGE =
  "저장된 할 일을 읽을 수 없습니다. 원래 데이터는 그대로 두었습니다. " +
  "지금 추가하거나 바꾸는 내용은 저장되지 않습니다.";
const SAVE_ERROR_MESSAGE =
  "할 일을 저장하지 못했습니다. 새로고침하거나 창을 닫으면 저장되지 않은 내용이 사라집니다.";

const storageMessage = document.getElementById("storage-message");
const progressText = document.getElementById("progress-text");
const progressBar = document.getElementById("progress-bar");
const addForm = document.getElementById("add-form");
const categorySelect = document.getElementById("category-select");
const textInput = document.getElementById("text-input");
const todoList = document.getElementById("todo-list");
const emptyMessage = document.getElementById("empty-message");

// All to-dos, in the order they were added.
let todos = [];

// Stays false when loading fails, so unreadable data is never overwritten.
let canSave = false;

// Keeps ids unique even when two to-dos are added in the same millisecond.
let idCounter = 0;

// An empty message hides the notice.
function showStorageMessage(message) {
  storageMessage.textContent = message;
  storageMessage.hidden = message === "";
}

function isValidTodo(value) {
  return (
    value !== null &&
    typeof value === "object" &&
    typeof value.id === "string" &&
    typeof value.text === "string" &&
    Object.hasOwn(CATEGORY_LABELS, value.category) &&
    typeof value.done === "boolean" &&
    typeof value.createdAt === "string"
  );
}

// Fills the todos array from localStorage. Call once, when the page opens.
function loadTodos() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    // null means nothing has been saved yet, which is not an error.
    const data = saved === null ? [] : JSON.parse(saved);
    if (!Array.isArray(data) || !data.every(isValidTodo)) {
      throw new Error("Saved data is not a valid to-do list.");
    }
    todos = data;
    canSave = true;
  } catch (error) {
    console.error("Could not load to-dos:", error);
    showStorageMessage(LOAD_ERROR_MESSAGE);
  }
}

// Writes the whole todos array to localStorage. Call after every change.
function saveTodos() {
  if (!canSave) {
    return; // the load error notice is still on the screen
  }
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(todos));
    showStorageMessage("");
  } catch (error) {
    console.error("Could not save to-dos:", error);
    showStorageMessage(SAVE_ERROR_MESSAGE);
  }
}

function createTodo(text, category) {
  const now = new Date();
  idCounter += 1;
  return {
    id: `${now.getTime()}-${idCounter}`,
    text: text,
    category: category,
    done: false,
    createdAt: now.toISOString(),
  };
}

function findTodo(id) {
  return todos.find((todo) => todo.id === id);
}

function setTodoDone(id, done) {
  findTodo(id).done = done;
  saveTodos();
}

function updateTodo(id, text, category) {
  const todo = findTodo(id);
  todo.text = text;
  todo.category = category;
  saveTodos();
}

function deleteTodo(id) {
  todos = todos.filter((todo) => todo.id !== id);
  saveTodos();
}

function createButton(type, label) {
  const button = document.createElement("button");
  button.type = type;
  button.textContent = label;
  return button;
}

// Builds the normal view of one to-do.
function createTodoElement(todo) {
  const item = document.createElement("li");
  item.className = "todo-item";
  item.classList.toggle("done", todo.done);

  const checkbox = document.createElement("input");
  checkbox.type = "checkbox";
  checkbox.className = "todo-checkbox";
  checkbox.checked = todo.done;
  checkbox.setAttribute("aria-label", `완료: ${todo.text}`);
  checkbox.addEventListener("change", () => {
    setTodoDone(todo.id, checkbox.checked);
    item.classList.toggle("done", checkbox.checked);
    updateProgress();
  });

  const category = document.createElement("span");
  category.className = `todo-category category-${todo.category}`;
  category.textContent = CATEGORY_LABELS[todo.category];

  // textContent shows the input as plain text, so typed HTML never runs.
  const text = document.createElement("span");
  text.className = "todo-text";
  text.textContent = todo.text;

  const editButton = createButton("button", "수정");
  editButton.addEventListener("click", () => {
    const editElement = createEditElement(findTodo(todo.id));
    item.replaceWith(editElement);
    editElement.querySelector("input").focus();
  });

  const deleteButton = createButton("button", "삭제");
  deleteButton.addEventListener("click", () => {
    if (confirm(`이 할 일을 삭제할까요?\n\n${todo.text}`)) {
      deleteTodo(todo.id);
      item.remove();
      updateEmptyMessage();
      updateProgress();
    }
  });

  const actions = document.createElement("div");
  actions.className = "todo-actions";
  actions.append(editButton, deleteButton);

  item.append(checkbox, category, text, actions);
  return item;
}

// Builds the edit view that takes the place of one to-do in the list.
function createEditElement(todo) {
  const item = document.createElement("li");
  item.className = "todo-item";

  // Copying the add form's controls keeps the choices and length limit the same.
  const select = categorySelect.cloneNode(true);
  select.removeAttribute("id");
  select.value = todo.category;

  const input = textInput.cloneNode(true);
  input.removeAttribute("id");
  input.value = todo.text;
  input.addEventListener("keydown", ignoreComposingEnter);

  const cancelButton = createButton("button", "취소");

  const form = document.createElement("form");
  form.className = "edit-form";
  form.append(select, input, createButton("submit", "저장"), cancelButton);
  item.append(form);

  // Goes back to the normal view, showing whatever the todos array holds.
  function closeEdit() {
    const todoElement = createTodoElement(findTodo(todo.id));
    item.replaceWith(todoElement);
    todoElement.querySelector("button").focus();
  }

  cancelButton.addEventListener("click", closeEdit);
  form.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !isComposing(event)) {
      closeEdit();
    }
  });
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const text = input.value.trim();
    if (text === "") {
      input.focus();
      return;
    }
    updateTodo(todo.id, text, select.value);
    closeEdit();
  });

  return item;
}

// Progress is never stored: it is always counted from the todos array.
function updateProgress() {
  const total = todos.length;
  const doneCount = todos.filter((todo) => todo.done).length;
  // Rounding down means 100% appears only when everything is done.
  // Multiplying first avoids decimal errors: 29 / 100 * 100 is 28.999...
  const percent = total === 0 ? 0 : Math.floor((doneCount * 100) / total);

  progressText.textContent = `진행률 ${percent}% (${doneCount}/${total}개 완료)`;
  progressBar.value = percent;
}

function updateEmptyMessage() {
  emptyMessage.hidden = todos.length > 0;
}

// Draws the whole list. Used only when the page opens: later changes touch
// just their own row, so an edit in progress on another row is not lost.
function renderAll() {
  todoList.replaceChildren(...todos.map(createTodoElement));
  updateEmptyMessage();
  updateProgress();
}

// True while a Korean character is still being composed.
// keyCode 229 covers browsers that do not set isComposing on that key press.
function isComposing(event) {
  return event.isComposing || event.keyCode === 229;
}

// Lets Enter confirm the character without also submitting the form.
function ignoreComposingEnter(event) {
  if (event.key === "Enter" && isComposing(event)) {
    event.preventDefault();
  }
}

textInput.addEventListener("keydown", ignoreComposingEnter);

// Runs for both the add button and the Enter key.
addForm.addEventListener("submit", (event) => {
  event.preventDefault(); // keeps the browser from reloading the page

  const text = textInput.value.trim();
  if (text !== "") {
    const todo = createTodo(text, categorySelect.value);
    todos.push(todo);
    saveTodos();
    todoList.append(createTodoElement(todo));
    updateEmptyMessage();
    updateProgress();
    textInput.value = "";
  }
  textInput.focus();
});

loadTodos();
renderAll();
