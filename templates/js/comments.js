const commentForm = document.forms.commentForm;
const commentFormContent = commentForm.text;
const commentFormParentInput = commentForm.parent;
const commentFormSubmit = commentForm.commentSubmit;
const commentPostId = commentForm.getAttribute('data-post-id');

commentForm.addEventListener('submit', createComment);

replyUser();  

function replyUser() {
  document.querySelectorAll('.btn-reply').forEach(e => {
    e.addEventListener('click', replyComment);
  });
}

function replyComment() {
  const commentUsername = this.getAttribute('data-comment-username');
  const commentMessageId = this.getAttribute('data-comment-id');
  commentFormContent.value = `${commentUsername}, `;
  commentFormContent.focus();
  commentFormParentInput.value = commentMessageId;
}
async function createComment(event) {
    event.preventDefault();
    commentFormSubmit.disabled = true;
    commentFormSubmit.innerText = "Отправить";
    try {
        const response = await fetch(`/post/${commentPostId}/comments/create/`, {
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken,
                'X-Requested-With': 'XMLHttpRequest',
            },
            body: new FormData(commentForm),
        });
        const comment = await response.json();

        let commentTemplate = `<ul class="comment-ul" id="comment-thread-${comment.id}">
                <li class="comment-li">
                    <div class="comment">
                        <div class="comment-meta">
                            <a class="comment-profile-link" href="${comment.get_absolute_url}">
                                <img class="comment-prifle-avatar" src="${comment.avatar}" alt="${comment.author}">
                                <h6 class="comment-prifle-username">${comment.author}</h6>
                            </a>
                            <time datetime="${comment.time_create}">
                                ${comment.time_create}
                            </time>
                        </div>
                        <div class="comment-content">
                            <p class="comment-text">${comment.text}</p>
                        </div>
                        <a class="comment-reply btn-reply" 
                            href="#commentForm" 
                            data-comment-id="${comment.id}"
                            data-comment-username="${comment.author}"></a>
                    </div>
                </li>
            </ul>`;
        if (comment.is_child) {
            document.querySelector(`#comment-thread-${comment.parent_id}`).insertAdjacentHTML("beforeend", commentTemplate);
        }
        else {
            document.querySelector('.comments').insertAdjacentHTML("beforeend", commentTemplate)
        }
        commentForm.reset()
        commentFormSubmit.disabled = false;
        commentFormSubmit.innerText = "Отправить";
        commentFormParentInput.value = null;
        replyUser();
    }
    catch (error) {
        console.log(error)
    }
}