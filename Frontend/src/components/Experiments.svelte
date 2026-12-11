<script>
    import Sequences    from './Sequences.svelte';
    let { aliquot } = $props();
</script>
<h2>Experiments</h2>
<button onclick={addSeq}>Add Sequence Data</button>
<button onclick={addInf}>Add Infection Experiment</button>

<Sequences {aliquot} />