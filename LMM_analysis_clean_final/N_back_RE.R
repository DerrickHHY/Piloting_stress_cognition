# Simplified from N_back_RTall.R: fit the final Dual N-Back RT LMM,
# report model fit/reliability diagnostics, and write participant-level
# random effects.
# Run from the LMM_analysis_clean_final project root.
# Output: RE_results/NBack_re.csv

suppressPackageStartupMessages({
  library(dplyr)
  library(lme4)
  library(lmerTest)
  library(effectsize)
  library(MuMIn)
  library(performance)
})

id_list <- c(
  "N3", "N6", "N8", "N9", "N15",
  "N17", "N19", "N20", "N21", "N22",
  "N23", "N24", "N25", "N26", "N27",
  "N29", "N30", "N31", "N32", "N39"
)

nback <- read.csv("Final_data/Nback_full.csv", stringsAsFactors = FALSE) %>%
  mutate(
    order = case_when(
      ID %in% id_list & condition == "CC" ~ "second",
      ID %in% id_list & condition == "CS" ~ "first",
      !(ID %in% id_list) & condition == "CC" ~ "first",
      !(ID %in% id_list) & condition == "CS" ~ "second",
      TRUE ~ NA_character_
    ),
    block = if_else(
      action %in% c("audio_block_1", "audio_block_2",
                    "visual_block_1", "visual_block_2"),
      "single", "dual"
    )
  ) %>%
  filter(!(Corr_A %in% c("0", "999"))) %>%
  filter(!(action %in% c("visual_block_1", "visual_block_2"))) %>%
  group_by(ID, condition, order, action) %>%
  mutate(
    group_mean = mean(RT_A, na.rm = TRUE),
    group_sd = sd(RT_A, na.rm = TRUE),
    upper_bound = group_mean + 3 * group_sd,
    lower_bound = group_mean - 3 * group_sd,
    is_outlier = RT_A > upper_bound | RT_A < lower_bound
  ) %>%
  filter(!is_outlier) %>%
  ungroup() %>%
  select(-group_mean, -group_sd, -upper_bound, -lower_bound, -is_outlier) %>%
  mutate(
    RT_A = RT_A * 1000,
    RT_A_bct = log(RT_A),
    condition = factor(condition, levels = c("CC", "CS")),
    order = factor(order, levels = c("first", "second")),
    # Reference level is dual; block2 therefore represents single - dual.
    block = factor(block, levels = c("dual", "single"))
  )

contrasts(nback$order) <- contr.treatment(2)
contrasts(nback$condition) <- contr.treatment(2)
contrasts(nback$block) <- contr.treatment(2)

model <- lmer(
  RT_A_bct ~ condition + order:condition + block +
    (1 + block + block:condition | ID),
  control = lmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)),
  data = nback
)

cat("Rows used:", nrow(nback), " IDs:", n_distinct(nback$ID), "\n")
print(summary(model))

# Model-fit and random-slope reliability diagnostics, restored from the
# original N_back_RTall.R analysis (eta^2, R2, ICC, bootstrap SNR).
cat("\n--- Partial eta squared ---\n")
print(effectsize::eta_squared(model, alternative = "two.sided"))
cat("\n--- R2 marginal / conditional ---\n")
print(MuMIn::r.squaredGLMM(model))
cat("\n--- ICC ---\n")
print(performance::icc(model, tolerance = 1e-10))

bootstrap_slope_snr <- function(model, slope, re_form,
                               seed = 123, nsim = 1000,
                               parallel = "multicore", ncpus = 4) {
  set.seed(seed)
  boot_res <- lme4::bootMer(
    model,
    FUN = function(fit) coef(fit)$ID[, slope],
    nsim = nsim,
    use.u = TRUE,
    re.form = re_form,
    parallel = parallel,
    ncpus = ncpus
  )
  true_variability <- sd(coef(model)$ID[, slope])
  boot_sd <- apply(boot_res$t, 2, sd)
  mean_uncertainty <- mean(boot_sd)
  true_variability / mean_uncertainty
}

nback_snr <- c(
  N_Block = bootstrap_slope_snr(
    model, "block2", ~ (1 + block + block:condition | ID)
  ),
  N_dual_condi = bootstrap_slope_snr(
    model, "blockdual:condition2", ~ (1 + block + block:condition | ID)
  ),
  N_sing_condi = bootstrap_slope_snr(
    model, "blocksingle:condition2", ~ (1 + block + block:condition | ID)
  )
)
cat("\n--- Bootstrap signal-to-noise ratios ---\n")
print(nback_snr)

re <- ranef(model)$ID
re$ID <- rownames(re)
rownames(re) <- NULL
re <- re %>%
  rename(
    N_Intercept = `(Intercept)`,
    N_Block = block2,
    N_dual_condi = `blockdual:condition2`,
    N_sing_condi = `blocksingle:condition2`
  )

dir.create("RE_results", showWarnings = FALSE)
write.csv(re, file.path("RE_results", "NBack_re.csv"), row.names = FALSE)
