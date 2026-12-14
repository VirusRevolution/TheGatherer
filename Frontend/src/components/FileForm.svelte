<script>
    import { post } from '../lib/api.svelte';
    let { caption = 'Upload file', context = {} } = $props();
    let file = $state(null);
    let description = $state(null);
    let status = '';
    let submitting = false;

    function handleFileChange(event) {
      file = event.currentTarget.files?.[0] ?? null;
    }

    async function onsubmit(event) {
      event.preventDefault();
      if (!file) {
        status = 'Please select a file.';
        return;
      }
      const formData = new FormData();
      formData.append('file', file);
      formData.append('description', description);
      formData.append('context', JSON.stringify(context));
      submitting = true;
      status = '';

      try {
        const response = await post('file', formData);
        console.log({response});

        if (!response.ok) {
          throw new Error(`Upload failed (${response.status})`);
        }

        status = 'Upload complete.';
        file = null;
        description = null;
        event.currentTarget.reset();
      } catch (error) {
        status = error instanceof Error ? error.message : 'Upload failed.';
      } finally {
        submitting = false;
      }
    }
</script>

<style>
    form{
        display: grid;
        grid-template-columns: 1fr 1fr;
    }
    label{
        text-align: right;
        padding: 5px;
    }
</style>

<h1>{caption}</h1>
<form {onsubmit}>
    <label>Description</label>
    <input type="text" bind:value={description} name="description" required />

    <label>File</label>
    <input type="file" name="file" onchange={handleFileChange} required />

    <span></span>
    <button type="submit" disabled={submitting||!file}>{submitting ? 'Uploading…' : 'Upload'}</button>

    {#if status}
    <p role="status">{status}</p>
    {/if}
</form>

<pre>
    <code>
        {JSON.stringify({context,file,submitting}, null, 2)}
    </code>
</pre>