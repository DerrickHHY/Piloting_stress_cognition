# Simplified from STROOP_RT_congruent_new.R: fit the final Stroop RT LMM,
# report model fit/reliability diagnostics, and write participant-level
# random effects.
# Run from the LMM_analysis_clean_final project root.
# Output: RE_results/Stroop_re.csv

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

stroop <- read.csv("Final_data/Stroop_full.csv", stringsAsFactors = FALSE) %>%
  mutate(
    order = case_when(
      ID %in% id_list & condition == "CC" ~ "second",
      ID %in% id_list & condition == "CS" ~ "first",
      !(ID %in% id_list) & condition == "CC" ~ "first",
      !(ID %in% id_list) & condition == "CS" ~ "second",
      TRUE ~ NA_character_
    ),
    resp.rt = resp.rt / 1000,
    resp.rt_bct = log(resp.rt),
    condition = factor(condition, levels = c("CC", "CS")),
    order = factor(order, levels = c("first", "second")),
    congruent = factor(congruent)
  ) %>%
  filter(!(corr %in% c("0")))

contrasts(stroop$order) <- contr.treatment(2)
contrasts(stroop$condition) <- contr.treatment(2)
contrasts(stroop$congruent) <- contr.treatment(2)

model <- lmer(
  resp.rt_bct ~ order + congruent + condition + (1 + condition | ID),
  control = lmerControl(optimizer = "bobyqa", optCtrl = list(maxfun = 2e5)),
  data = stroop
)

cat("Rows used:", nrow(stroop), " IDs:", n_distinct(stroop$ID), "\n")
print(summary(model))

# Model-fit and random-slope reliability diagnostics, restored from the
# original STROOP_RT_congruent_new.R analysis (eta^2, R2, ICC, bootstrap SNR).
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

stroop_snr <- c(
  S_condi = bootstrap_slope_snr(
    model, "condition2", ~ (1 + condition | ID)
  )
)
cat("\n--- Bootstrap signal-to-noise ratios ---\n")
print(stroop_snr)

re <- ranef(model)$ID
re$ID <- rownames(re)
rownames(re) <- NULL
re <- re %>%
  rename(
    S_Intercept = `(Intercept)`,
    S_condi = condition2
  )

dir.create("RE_results", showWarnings = FALSE)
write.csv(re, file.path("RE_results", "Stroop_re.csv"), row.names = FALSE)
