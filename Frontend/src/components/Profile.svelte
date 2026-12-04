<script>
    import { post } from '../lib/api.svelte.js';
    import { user } from '../lib/user.svelte.js';

    let { onemailchange } = $props();

    let draftName  = $state(user.name ?? "");
    let draftEmail = $state(user.email ?? "");
    let saving     = $state(false);
    let message    = $state("");
    let emailChanged = $derived(draftEmail !== user.email);

    async function onsubmit(event){
        event.preventDefault();
        if (saving) return;

        const name = draftName;
        const email = draftEmail;
        const changingEmail = emailChanged;
        saving = true;
        message = "";
        try {
            const response = await post("user/update", { email, name });
            if (response.status === 204) {
                if (changingEmail) {
                    onemailchange(email);
                } else {
                    user.name = name;
                    message = "Name saved.";
                }
            } else if (response.status === 401) {
                message = "Your session ended. Reload the page to sign in again.";
            } else if (response.status === 422) {
                const error = await response.json().catch(() => null);
                const missingSession = Array.isArray(error?.detail) &&
                    error.detail.some(({ loc }) => loc?.[0] === "cookie" && loc[1] === "session_id");
                message = missingSession
                    ? "Your session ended. Reload the page to sign in again."
                    : "Check your name and email and try again.";
            } else {
                 message = "Unable to save your profile. Please try again."
            }
        } catch {
            message = "Unable to reach the server. Please try again.";
        } finally {
            saving = false;
        }
    }
</script>

<section>
    <h2>Profile</h2>
    <form {onsubmit}>
        <label>
            Name
            <input bind:value={draftName} type="text" required pattern=".*\S.*" title="Enter a name with at least one non-space character." disabled={saving}/>
        </label>
        <label>
            Email address
            <input bind:value={draftEmail} type="email" required disabled={saving}/>
        </label>
        {#if emailChanged}
            <p>Saving a new email will sign you out.</p>
        {/if}
        <button type="submit" disabled={saving}>{saving ? "Saving…" : "Save changes"}</button>
        <p role="status">{message}</p>
    </form>
</section>